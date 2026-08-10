---
description: UK parliament dig — your MP, voting records, debates, bills, written questions
argument-hint: "[MP name | constituency | topic]"
---

Parliament task: $ARGUMENTS

All open, via `fetch_api`:
- **Find MP**: https://members-api.parliament.uk/api/Location/Constituency/Search?searchText=<place>
  then https://members-api.parliament.uk/api/Members/Search?ConstituencyId=... or
  ...?Name=<mp name>. Member detail: /api/Members/<id>
- **Votes**: https://commonsvotes-api.parliament.uk/data/divisions.json/search?queryParameters.searchTerm=<topic>
  Member's votes: ...?queryParameters.memberId=<id>
- **Debates (Hansard)**: https://hansard-api.parliament.uk/search/debates.json?queryParameters.searchTerm=<topic>
- **Written questions**: https://questions-statements-api.parliament.uk/api/writtenquestions/questions?searchTerm=<topic>
  (&askingMemberId=<id>)
- **Bills**: https://bills-api.parliament.uk/api/v1/Bills?SearchTerm=<topic>&CurrentHouse=All

Playbook "what has my MP done about X": constituency → member id → voting
record + written questions + Hansard mentions. Report votes with dates and
division names; distinguish speaking from voting.
