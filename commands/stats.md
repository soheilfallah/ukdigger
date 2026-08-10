---
description: UK statistics dig — ONS releases, labour market, population, census data
argument-hint: "[topic, place, or statistic]"
---

UK statistics task: $ARGUMENTS

All open, via `fetch_api`:
- **ONS search** (bulletins, datasets, time series):
  https://api.beta.ons.gov.uk/v1/search?q=<terms>&content_type=bulletin
  Dataset list: https://api.beta.ons.gov.uk/v1/datasets
  A dataset's latest version links to its observations and CSV downloads.
- **NOMIS** (labour market, census, benefits at any geography):
  https://www.nomisweb.co.uk/api/v01/dataset/def.sdmx.json — discovery;
  example (employment by local authority):
  https://www.nomisweb.co.uk/api/v01/dataset/NM_1_1.data.json?geography=TYPE480&measures=20100&time=latest
- **Headline figures** (inflation, GDP): find the ONS bulletin via search,
  then quote its figures with the release date.

Always report the period each figure covers and the release date — never
present an old statistic as current. For local comparisons, prefer NOMIS
(same measure across geographies) over stitching separate bulletins.
