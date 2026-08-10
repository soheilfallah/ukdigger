---
description: UK environment dig — floods, air quality, carbon intensity, water
argument-hint: "[place or question]"
---

Environment task: $ARGUMENTS

All open, via `fetch_api`:
- **Flood warnings** (live): https://environment.data.gov.uk/flood-monitoring/id/floods
  River/sea levels: .../id/stations?parameter=level&town=<town>, readings at
  .../id/stations/<id>/readings?latest
- **Carbon intensity** (National Grid): https://api.carbonintensity.org.uk/intensity
  Regional: https://api.carbonintensity.org.uk/regional/postcode/<outcode>
  Forecast: .../intensity/<from>/fw48h (from = ISO timestamp, e.g.
  2026-08-10T12:00Z; regional: .../regional/intensity/<from>/fw48h/postcode/<outcode>)
  — good for "when to run the washing machine".
- **Air quality** (DEFRA UK-AIR): discover via `search_apis('air quality')`;
  fallback https://uk-air.defra.gov.uk/sos-ukair/api/v1/ (JSON, stations+series).
- **Bathing water quality**: https://environment.data.gov.uk/doc/bathing-water.json
  (profiles + latest classification per beach).
- **Hydrology/rainfall**: https://environment.data.gov.uk/hydrology/id/stations

Give figures with units and timestamps; for warnings, quote severity level
names (Severe Flood Warning > Flood Warning > Flood Alert) exactly.
