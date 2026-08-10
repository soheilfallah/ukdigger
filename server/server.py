# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "mcp>=1.2,<2",
#     "httpx>=0.27",
#     "python-dotenv>=1.0",
# ]
# ///
"""UK Digger MCP server — the data core of the ukdigger plugin.

One server, three layers:
1. Catalogue discovery — every API on www.api.gov.uk (co-cddo catalogue CSV,
   auto-downloaded, cached weekly).
2. Keyed convenience tools — Companies House and EPC.
3. fetch_api — universal GET against any catalogued or curated open UK gov
   host, auto-attaching auth for hosts we hold keys for.

Keys (either plugin settings/env vars, or a local server/.env for dev):
  COMPANIES_HOUSE_API_KEY  basic auth, key as username
  EPC_BEARER_TOKEN         Authorization: Bearer
Transport: stdio.
"""

import csv
import io
import json
import os
import tempfile
import time
from pathlib import Path
from typing import Any, Optional
from urllib.parse import urlparse

import httpx
from mcp.server.fastmcp import FastMCP

try:
    from dotenv import dotenv_values

    # Fill gaps only: a non-empty real env var (e.g. from plugin userConfig)
    # always wins; blank-string vars don't mask a local .env.
    for _k, _v in dotenv_values(Path(__file__).with_name(".env")).items():
        if _v and not os.getenv(_k):
            os.environ[_k] = _v
except ModuleNotFoundError:
    pass

CATALOGUE_URL = "https://raw.githubusercontent.com/co-cddo/api-catalogue/main/data/catalogue.csv"
# Cache outside the plugin install dir (which shouldn't be written to).
CACHE_FILE = Path(os.getenv("UKDIGGER_CACHE_DIR") or tempfile.gettempdir()) / "ukdigger_catalogue_cache.csv"
CACHE_MAX_AGE = 7 * 86400
TIMEOUT = 30.0
MAX_BODY = 20_000

CSV_COLUMNS = ("name", "description", "provider", "maintainer", "url", "documentation")

CH_HOST = "api.company-information.service.gov.uk"
EPC_HOST = "api.get-energy-performance-data.communities.gov.uk"

# Known-good open/keyed UK public-sector hosts not (all) in the catalogue.
# The commands layer (commands/*.md) documents the endpoints on each.
EXTRA_HOSTS = {
    CH_HOST,
    EPC_HOST,
    "api.postcodes.io",
    "data.police.uk",
    "api.ratings.food.gov.uk",
    "environment.data.gov.uk",
    "landregistry.data.gov.uk",
    "members-api.parliament.uk",
    "hansard-api.parliament.uk",
    "commonsvotes-api.parliament.uk",
    "questions-statements-api.parliament.uk",
    "bills-api.parliament.uk",
    "www.legislation.gov.uk",
    "www.find-court-tribunal.service.gov.uk",
    "directory.spineservices.nhs.uk",
    "api.nhs.uk",
    "api.tfl.gov.uk",
    "api.carbonintensity.org.uk",
    "uk-air.defra.gov.uk",
    "api.os.uk",
    "www.gov.uk",
    "api.beta.ons.gov.uk",
    "www.nomisweb.co.uk",
}

mcp = FastMCP(
    "ukdigger",
    instructions="""UK Digger — direct line into UK government data and services.

Layers:
- search_apis / get_api_details / list_providers: discover any of the ~230
  APIs on www.api.gov.uk (NHS, HMRC, DVLA, Land Registry, ...).
- search_companies / get_company: live Companies House register (keyed).
- search_epc: live Energy Performance Certificates (keyed).
- fetch_api: GET any catalogued or curated open UK gov endpoint. Auth for
  Companies House and EPC hosts is attached automatically.

The /ukdigger:* commands document per-sector endpoints (business, property,
immigration, local-area, health, parliament, law, transport, environment,
stats).""",
)

_apis: list[dict[str, str]] = []
_loaded_at = 0.0


def _parse_catalogue(text: str) -> list[dict[str, str]]:
    """Parse and validate the catalogue CSV; raise ValueError if it isn't one."""
    reader = csv.DictReader(io.StringIO(text))
    if not set(CSV_COLUMNS) <= set(reader.fieldnames or []):
        raise ValueError(f"unexpected catalogue columns: {reader.fieldnames}")
    rows = list(reader)
    if not rows:
        raise ValueError("catalogue is empty")
    for row in rows:
        for col in CSV_COLUMNS:
            row[col] = row.get(col) or ""
        # CSV stores newlines as literal backslash-n
        row["description"] = row["description"].replace("\\n", "\n")
    return rows


def _load_catalogue() -> list[dict[str, str]]:
    global _apis, _loaded_at
    if _apis and time.time() - _loaded_at < CACHE_MAX_AGE:
        return _apis
    rows = None
    fresh = CACHE_FILE.exists() and time.time() - CACHE_FILE.stat().st_mtime < CACHE_MAX_AGE
    if fresh:
        try:
            rows = _parse_catalogue(CACHE_FILE.read_text(encoding="utf-8"))
        except Exception:
            rows = None  # torn/garbage cache: fall through to re-download
    if rows is None:
        try:
            r = httpx.get(CATALOGUE_URL, timeout=TIMEOUT, follow_redirects=True)
            r.raise_for_status()
            rows = _parse_catalogue(r.text)
            tmp = CACHE_FILE.with_suffix(".tmp")
            tmp.write_text(r.text, encoding="utf-8")
            os.replace(tmp, CACHE_FILE)
        except Exception as e:
            if CACHE_FILE.exists():  # offline: stale cache beats nothing
                try:
                    rows = _parse_catalogue(CACHE_FILE.read_text(encoding="utf-8"))
                except Exception:
                    rows = None
            if rows is None:
                raise RuntimeError(
                    f"Could not download the api.gov.uk catalogue and no local cache exists ({e}). "
                    "Check network access and retry."
                ) from e
    _apis, _loaded_at = rows, time.time()
    return _apis


def _summary(row: dict[str, str]) -> dict[str, str]:
    desc = row["description"].replace("\n", " ")
    return {
        "name": row["name"],
        "provider": row["provider"],
        "url": row["url"],
        "documentation": row["documentation"],
        "description": desc[:300] + ("…" if len(desc) > 300 else ""),
    }


def _bounded(data: Any) -> str:
    """Serialize to JSON, wrapping oversized payloads instead of slicing them mid-string."""
    body = json.dumps(data, indent=1)
    if len(body) > MAX_BODY:
        return json.dumps({"truncated": True, "body": body[:MAX_BODY]})
    return body


# --------------------------------------------------------------------------
# Catalogue discovery
# --------------------------------------------------------------------------


@mcp.tool()
def search_apis(query: str, provider: Optional[str] = None, max_results: int = 20) -> str:
    """Search the UK government API catalogue (api.gov.uk) by keyword.

    Matches name, description, provider, maintainer. Optional provider
    substring filter, e.g. 'NHS', 'hm-revenue'.
    """
    q = query.lower()
    hits = []
    for row in _load_catalogue():
        if provider and provider.lower() not in row["provider"].lower():
            continue
        hay = " ".join((row["name"], row["description"], row["provider"], row["maintainer"])).lower()
        if all(term in hay for term in q.split()):
            hits.append(_summary(row))
    return json.dumps({"total_matches": len(hits), "results": hits[:max_results]}, indent=1)


@mcp.tool()
def get_api_details(name: str) -> str:
    """Full catalogue record for one API (exact name preferred, substring ok):
    endpoint URL, documentation/registration link, license, maintainer, provider."""
    rows = _load_catalogue()
    n = name.lower()
    exact = [r for r in rows if r["name"].lower() == n]
    matches = exact or [r for r in rows if n in r["name"].lower()]
    if not matches:
        return json.dumps({"error": f"No API named '{name}'. Try search_apis first."})
    if len(matches) > 5:
        return json.dumps({"error": "Name too ambiguous", "candidates": [r["name"] for r in matches[:20]]})
    return json.dumps(matches, indent=1)


@mcp.tool()
def list_providers() -> str:
    """All departments/organisations in the api.gov.uk catalogue with API counts."""
    counts: dict[str, int] = {}
    for row in _load_catalogue():
        counts[row["provider"]] = counts.get(row["provider"], 0) + 1
    ranked = sorted(counts.items(), key=lambda kv: -kv[1])
    return json.dumps({"total_apis": sum(counts.values()), "providers": dict(ranked)}, indent=1)


# --------------------------------------------------------------------------
# Companies House (keyed)
# --------------------------------------------------------------------------

_NO_CH_KEY = ("COMPANIES_HOUSE_API_KEY not configured. Set it in the plugin's "
              "settings, or in server/.env for local dev. Free key: "
              "https://developer.company-information.service.gov.uk/")


def _ch_get(path: str, params: Optional[dict] = None) -> dict | list:
    key = os.getenv("COMPANIES_HOUSE_API_KEY")
    if not key:
        return {"error": _NO_CH_KEY}
    try:
        r = httpx.get(f"https://{CH_HOST}{path}", params=params, auth=(key, ""),
                      timeout=TIMEOUT, follow_redirects=True)
        if r.status_code == 404:
            return {"error": "not found"}
        r.raise_for_status()
        return r.json()
    except httpx.HTTPError as e:
        return {"error": str(e)}


@mcp.tool()
def search_companies(query: str, max_results: int = 10) -> str:
    """Search the live Companies House register by name or number.

    Use for company name availability checks (an active company with the
    'same' name — ignoring punctuation, case and endings like Ltd — blocks
    registration), due diligence, and finding company numbers for get_company.
    """
    data = _ch_get("/search/companies", {"q": query, "items_per_page": max_results})
    if isinstance(data, dict) and "items" in data:
        slim = [
            {
                "title": i.get("title"),
                "company_number": i.get("company_number"),
                "status": i.get("company_status"),
                "type": i.get("company_type"),
                "incorporated": i.get("date_of_creation"),
                "address": i.get("address_snippet"),
            }
            for i in data["items"]
        ]
        return json.dumps({"total_results": data.get("total_results"), "items": slim}, indent=1)
    return json.dumps(data, indent=1)


@mcp.tool()
def get_company(company_number: str, section: str = "profile") -> str:
    """Companies House record for one company by number.

    section: 'profile' (registered office, status, SIC codes, accounts due),
    'officers', 'filing-history', 'persons-with-significant-control',
    'charges', 'registered-office-address'.
    """
    path = f"/company/{company_number}"
    if section != "profile":
        path += f"/{section}"
    return _bounded(_ch_get(path))


# --------------------------------------------------------------------------
# EPC (keyed)
# --------------------------------------------------------------------------


@mcp.tool()
def search_epc(postcode: Optional[str] = None, address: Optional[str] = None,
               kind: str = "domestic", max_results: int = 10) -> str:
    """Search live Energy Performance Certificates (MHCLG).

    kind: 'domestic' or 'non-domestic'. Filter by postcode and/or address.
    Returns certificate number, address, current band, registration date.
    """
    token = os.getenv("EPC_BEARER_TOKEN")
    if not token:
        return json.dumps({"error": "EPC_BEARER_TOKEN not configured. Set it in the plugin's "
                                    "settings, or in server/.env for local dev. Free token: "
                                    "https://get-energy-performance-data.communities.gov.uk/"})
    params: dict[str, Any] = {"page_size": max_results}
    if postcode:
        params["postcode"] = postcode
    if address:
        params["address"] = address
    if not (postcode or address):
        return json.dumps({"error": "Give at least a postcode or address."})
    try:
        r = httpx.get(f"https://{EPC_HOST}/api/{kind}/search", params=params,
                      headers={"Authorization": f"Bearer {token}", "Accept": "application/json"},
                      timeout=TIMEOUT, follow_redirects=True)
    except httpx.HTTPError as e:
        return json.dumps({"error": str(e)})
    if r.status_code != 200:
        return json.dumps({"status": r.status_code, "body": r.text[:500]})
    try:
        return _bounded(r.json())
    except ValueError:
        return json.dumps({"status": r.status_code, "body": r.text[:500]})


# --------------------------------------------------------------------------
# Universal fetch
# --------------------------------------------------------------------------


def _host_allowed(host: str, allowed: set) -> bool:
    return host in allowed or any(host.endswith("." + a) for a in allowed)


@mcp.tool()
def fetch_api(url: str, params: Optional[dict[str, Any]] = None,
              headers: Optional[dict[str, str]] = None) -> str:
    """GET any UK government API endpoint (https only) and return the response.

    Allowed hosts: everything in the api.gov.uk catalogue plus curated open
    hosts (postcodes.io, data.police.uk, parliament, legislation.gov.uk,
    TfL, NHS ODS, food hygiene, Land Registry, ONS/NOMIS, ...). Auth for
    Companies House and EPC is attached automatically when keys are
    configured. Response truncated to 20k chars.
    """
    parsed = urlparse(url)
    if parsed.scheme != "https":
        return json.dumps({"error": "https URLs only."})
    host = parsed.hostname or ""
    allowed = ({urlparse(r["url"]).hostname for r in _load_catalogue()} - {None, ""}) | EXTRA_HOSTS
    if not _host_allowed(host, allowed):
        return json.dumps({"error": f"Host '{host}' not in the UK gov allowlist. Use search_apis to find endpoints."})
    hdrs = {"Accept": "application/json", **(headers or {})}
    auth = None
    if host == CH_HOST and os.getenv("COMPANIES_HOUSE_API_KEY"):
        auth = (os.getenv("COMPANIES_HOUSE_API_KEY"), "")
    elif host == EPC_HOST and os.getenv("EPC_BEARER_TOKEN"):
        hdrs.setdefault("Authorization", f"Bearer {os.getenv('EPC_BEARER_TOKEN')}")
    elif host == "api.ratings.food.gov.uk":
        hdrs.setdefault("x-api-version", "2")
    try:
        r = httpx.get(url, params=params, headers=hdrs, auth=auth,
                      timeout=TIMEOUT, follow_redirects=True)
    except httpx.HTTPError as e:
        return json.dumps({"error": str(e)})
    # Redirects may leave the allowlist; never return off-list content.
    final_host = r.url.host or ""
    if not _host_allowed(final_host, allowed):
        return json.dumps({"error": f"Request redirected off-allowlist to '{final_host}'; response withheld.",
                           "final_url": str(r.url)})
    body = r.text[:MAX_BODY]
    try:
        body = json.dumps(r.json(), indent=1)[:MAX_BODY]
    except ValueError:
        pass
    return json.dumps({"status": r.status_code, "url": str(r.url), "body": body})


if __name__ == "__main__":
    mcp.run()
