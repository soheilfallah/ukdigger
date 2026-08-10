---
description: UK business dig — company name availability, register lookups, due diligence, tax pointers
argument-hint: "[company name | number | task]"
---

UK business task: $ARGUMENTS

Tools (ukdigger server, Companies House key configured):
- `search_companies(query)` — live register search.
- `get_company(company_number, section)` — section: profile | officers |
  filing-history | persons-with-significant-control | charges |
  registered-office-address.

Playbooks:
- **Name availability**: `search_companies` with the proposed name. A name is
  blocked if an ACTIVE company has the "same" name under Companies House
  rules — comparison ignores case, punctuation, and endings (Ltd/Limited),
  and treats look/sound-alikes ("&"/"and") as the same. Report exact and
  near matches with their status; dissolved companies don't block. For
  "too like" nuances cite https://www.gov.uk/api/content/limited-company-formation
- **Due diligence**: profile (status, SIC, accounts overdue?) → officers
  (disqualifications?) → filing-history (late filings?) → PSC (who owns it).
- **Charity check**: GOV.UK search for the register of charities entry
  (the Charity Commission's own API needs a subscription key we don't
  bundle — say so if asked for deep charity data).
- **Tax/VAT/PAYE rules**: GOV.UK Content API via `fetch_api`
  (https://www.gov.uk/api/content/vat-registration etc.). HMRC's own APIs
  (VAT MTD, Self Assessment) need OAuth via developer.service.hmrc.gov.uk —
  find them with `search_apis(provider='hm-revenue')` and give the link.

Answer from live register data, quote company numbers, and state clearly
whether a proposed name is available.
