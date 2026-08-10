---
description: UK property dig — EPC certificates, sold prices, flood risk for an address or postcode
argument-hint: "[address or postcode]"
---

UK property task: $ARGUMENTS

Tools/endpoints:
- **EPC**: `search_epc(postcode=..., address=..., kind='domestic'|'non-domestic')`
  (keyed, configured) — energy band, certificate number, registration date.
- **Sold prices** (HM Land Registry Price Paid, open) via `fetch_api`:
  https://landregistry.data.gov.uk/data/ppi/transaction-record.json?propertyAddress.postcode=SW1A%202AA&_pageSize=20
- **Flood risk / live warnings** (Environment Agency, open) via `fetch_api`:
  https://environment.data.gov.uk/flood-monitoring/id/floods (filter ?county=)
  Long-term risk guidance: https://www.gov.uk/api/content/check-long-term-flood-risk
- **Area context**: https://api.postcodes.io/postcodes/<POSTCODE> — council,
  constituency, coordinates (feed lat/lng into other lookups).

Playbook for "tell me about this property/postcode": postcode lookup →
EPC certificates → recent sold prices → flood status. Present as a short
brief with figures and dates. Caveat every answer: figures are official
records, not a valuation — Price Paid lags weeks and omits some transfer
types, and an EPC band can be up to 10 years old.
