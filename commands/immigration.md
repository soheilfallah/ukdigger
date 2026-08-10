---
description: UK immigration dig — current official visa/citizenship rules straight from GOV.UK
argument-hint: "[visa type or question]"
---

UK immigration question: $ARGUMENTS

There is no public "immigration API" — the authoritative source is GOV.UK
guidance, and the Content API serves every page as structured JSON, keyless,
via `fetch_api`:

1. Find the page: https://www.gov.uk/api/search.json?q=<terms>&count=5
2. Fetch it: https://www.gov.uk/api/content/<slug>
   Guide pages return all chapters in details.parts (eligibility, fees,
   documents, apply, extend, switch).

Common slugs: skilled-worker-visa, uk-family-visa, student-visa,
graduate-visa, health-care-worker-visa, innovator-founder-visa,
global-talent-visa, apply-citizenship-british-citizen, settle-in-the-uk,
check-uk-visa, healthcare-immigration-application.

The full Immigration Rules live under
https://www.gov.uk/api/content/guidance/immigration-rules — fetch specific
appendices when precision matters (e.g. .../immigration-rules-appendix-skilled-worker).

Answer ONLY from the fetched current text — never from memory, fees and
thresholds change. Quote fees/dates exactly, link the source pages, and be
clear this is official guidance, not legal advice.
