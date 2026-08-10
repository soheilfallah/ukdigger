---
description: UK local-area dig — postcode intel, crime, food hygiene, council
argument-hint: "[postcode or place]"
---

Local-area task: $ARGUMENTS

All open, via `fetch_api`:
- **Postcode**: https://api.postcodes.io/postcodes/<POSTCODE> — council,
  ward, constituency, lat/lng. Nearest: .../postcodes?lon=&lat=
- **Crime** (Police API): https://data.police.uk/api/crimes-street/all-crime?lat=<lat>&lng=<lng>
  (last full month; add &date=YYYY-MM for a specific month). Categories:
  https://data.police.uk/api/crime-categories?date=YYYY-MM
  Neighbourhood team: https://data.police.uk/api/locate-neighbourhood?q=<lat>,<lng>
- **Food hygiene** (FSA, x-api-version header auto-set):
  https://api.ratings.food.gov.uk/Establishments?address=<postcode>&pageSize=10
- **Council services**: GOV.UK content, e.g.
  https://www.gov.uk/api/content/find-local-council

Playbook for "what's this area like": postcode → crime counts by category →
food hygiene of nearby places → council/constituency. Summarise with numbers,
not vibes; note the crime data month. Crime counts cover a 1-mile radius
around the postcode's coordinates with locations snapped to anonymised
approximate points — never present them as postcode- or address-level figures.
