# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "mcp>=1.2,<2",
#     "httpx>=0.27",
#     "python-dotenv>=1.0",
# ]
# ///
"""Smoke test: uv run --script test_server.py — exercises every layer once.

Needs network. Keyed sections skip cleanly when the key isn't configured.
"""
import json
import os

import server

apis = server._load_catalogue()
assert len(apis) > 200, f"catalogue suspiciously small: {len(apis)}"

hits = json.loads(server.search_apis("flood"))
assert hits["total_matches"] >= 1, "no flood APIs found"
detail = json.loads(server.get_api_details(hits["results"][0]["name"]))
assert detail[0]["url"].startswith("http")
provs = json.loads(server.list_providers())
assert provs["total_apis"] == len(apis)

if os.getenv("COMPANIES_HOUSE_API_KEY"):
    ch = json.loads(server.search_companies("TESCO"))
    assert ch.get("items"), ch
    prof = json.loads(server.get_company(ch["items"][0]["company_number"]))
    assert prof.get("company_name") or prof.get("truncated"), prof
    ch_note = f"CH ok ({ch['total_results']} matches)"
else:
    ch_note = "CH SKIPPED (no key)"

if os.getenv("EPC_BEARER_TOKEN"):
    epc = json.loads(server.search_epc(postcode="E1 6AN", max_results=1))
    assert epc.get("data") or epc.get("truncated"), f"EPC search failed: {epc}"
    epc_note = "EPC ok"
else:
    epc_note = "EPC SKIPPED (no token)"

open_hit = json.loads(server.fetch_api("https://api.postcodes.io/postcodes/SW1A1AA"))
assert open_hit["status"] == 200, open_hit
blocked = json.loads(server.fetch_api("https://example.com/"))
assert "error" in blocked, "host allowlist not enforced"
http_blocked = json.loads(server.fetch_api("http://api.postcodes.io/postcodes/SW1A1AA"))
assert "error" in http_blocked, "http not rejected"

print(f"OK — {len(apis)} catalogue APIs, {len(provs['providers'])} providers; "
      f"{ch_note}; {epc_note}; open fetch 200; allowlist + https enforced")
