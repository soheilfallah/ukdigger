---
description: Answer any UK government question — routes to the right APIs automatically
argument-hint: "[any UK gov question]"
---

Answer this UK government question using live official data: $ARGUMENTS

Method:
1. Pick the sector and prefer its dedicated endpoints (see the other
   commands: /ukdigger:business, /ukdigger:property, /ukdigger:immigration,
   /ukdigger:local-area, /ukdigger:health, /ukdigger:parliament,
   /ukdigger:law, /ukdigger:transport, /ukdigger:environment, /ukdigger:stats).
2. Sectors without a dedicated command (education/schools, tax, benefits,
   pensions, charities, ...) route through the next two steps.
3. If no sector fits, run `search_apis` on the ukdigger server to find the
   right API in the api.gov.uk catalogue, then `fetch_api` it.
4. For anything that is guidance rather than data (rules, eligibility,
   processes), use the GOV.UK APIs — both keyless via `fetch_api`:
   - Search: https://www.gov.uk/api/search.json?q=<terms>&count=5
   - Page content: https://www.gov.uk/api/content/<page-slug>
5. Always answer from the fetched data, cite the source page/API, and say
   when something needs a key we don't hold (give its registration link from
   `get_api_details`).

Never answer a UK-rules question from memory when the Content API can give
the current official text.
