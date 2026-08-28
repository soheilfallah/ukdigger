# Changelog

## Unreleased

- License changed from PolyForm Noncommercial 1.0.0 to MIT.

## 0.1.0 — 2026-08-10

Initial public release.

- MCP server with three layers: api.gov.uk catalogue discovery
  (`search_apis`, `get_api_details`, `list_providers`), keyed tools
  (`search_companies`, `get_company`, `search_epc`), and an allowlisted
  universal `fetch_api` (https-only, redirect-checked, auto-auth).
- 11 sector commands: dig, business, property, immigration, local-area,
  health, parliament, law, transport, environment, stats.
- Keys via plugin userConfig (or a local `server/.env` for development).
- Portable launcher: `uv run --script` with PEP 723 inline dependencies.
