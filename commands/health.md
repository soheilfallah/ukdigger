---
description: UK health dig — NHS organisations, GP/hospital lookups, NHS API discovery
argument-hint: "[postcode | organisation | question]"
---

UK health task: $ARGUMENTS

Endpoints:
- **NHS organisation directory** (ODS, open) via `fetch_api`:
  https://directory.spineservices.nhs.uk/ORD/2-0-0/organisations?PostCode=<postcode>&Status=Active
  (&PrimaryRoleId=RO177 GP practices, RO182 pharmacies, RO197 NHS trusts,
  RO198 NHS trust sites i.e. physical hospitals; single org:
  .../organisations/<ODS-code>)
- **NHS service/condition guidance**: GOV.UK + NHS website content via
  https://www.gov.uk/api/search.json?q=... — for clinical content say it's
  from the NHS website and link it.
- **NHS Digital's 90+ clinical APIs** (patient data, prescriptions, referrals)
  are restricted — discover with `search_apis(provider='nhs')` and
  `get_api_details` for access processes. Never claim we can reach patient data.

For "find my nearest GP/hospital/pharmacy": postcode → ODS query with the
right role → present names, addresses, ODS codes.
