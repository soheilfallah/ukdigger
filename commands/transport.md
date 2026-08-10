---
description: UK transport dig — TfL live status, journey planning, vehicle checks
argument-hint: "[journey | line | vehicle question]"
---

Transport task: $ARGUMENTS

Endpoints via `fetch_api`:
- **TfL** (open without key, rate-limited):
  Tube status: https://api.tfl.gov.uk/Line/Mode/tube/Status
  Journey: https://api.tfl.gov.uk/Journey/JourneyResults/<from>/to/<to>
  (postcodes or station names work). Stops: https://api.tfl.gov.uk/StopPoint/Search/<name>
- **National rail / bus outside London**: no simple open API — use GOV.UK
  content for operator info; the Bus Open Data Service needs registration
  (find via `search_apis('bus')`).
- **Vehicle checks** (DVLA/DVSA, keyed — we don't hold keys):
  MOT history and Vehicle Enquiry APIs — `search_apis(provider='driver')` +
  `get_api_details` for registration links. Free keyless fallback for tax/MOT
  status guidance: https://www.gov.uk/api/content/check-vehicle-tax
- **Roadworks/road status**: https://api.tfl.gov.uk/Road (London).

For journeys, give the fastest option with line status caveats from the
same call batch.
