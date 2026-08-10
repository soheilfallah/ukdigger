# Security

## API keys

- Keys are supplied via the plugin's settings (userConfig) or a local
  `server/.env` (git-ignored). Never commit keys; `.env` and the catalogue
  cache are excluded by `.gitignore`.
- Both bundled integrations use free per-user keys: Companies House
  (developer.company-information.service.gov.uk) and EPC
  (get-energy-performance-data.communities.gov.uk). Rotate a key from the
  same portal if you suspect exposure.

## What the server can reach

`fetch_api` only issues GET requests, https-only, to hosts on the
api.gov.uk catalogue or a curated open-data allowlist, and refuses to
return responses that redirect off-allowlist. There are no tools that
write files, execute code, or read arbitrary environment variables.

## Reporting

Found a vulnerability? Open a GitHub issue marked "security" (no exploit
details), or email the address on the GitHub profile; details can move to
a private channel from there.
