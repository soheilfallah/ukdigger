---
description: UK law dig — legislation text, courts and tribunals, official rules
argument-hint: "[act, topic, or court search]"
---

UK law task: $ARGUMENTS

Endpoints via `fetch_api`:
- **Legislation** (open): search
  https://www.legislation.gov.uk/search?text=<terms>&results-format=atom
  A known act's text: https://www.legislation.gov.uk/ukpga/<year>/<chapter>/data.xml
  (sections: .../section/<n>/data.xml; note responses are XML/Atom, not JSON)
- **Find a court/tribunal** (open):
  https://www.find-court-tribunal.service.gov.uk/search/results.json?postcode=<postcode>
  (or ...?q=<name>) — address, contacts, areas of law handled.
- **Practical rules** (employment law, tenancy, consumer rights): GOV.UK
  Content API — https://www.gov.uk/api/search.json?q=... then /api/content/<slug>.

Always: current in-force text from legislation.gov.uk over memory; note
whether a provision has pending amendments (the XML metadata flags them).
This is source material, not legal advice — say so when stakes are high.
