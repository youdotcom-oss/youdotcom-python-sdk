# KnowledgeCompanyRow

A company record in a `type: companies` knowledge card. Empty fields are omitted by the API, so every field is optional.

`is_enrichable` indicates which additional company fields are on file. `enrich_company_id` identifies the record for `POST /v1/enrich`.

## Example Usage

```python
import os
from youdotcom import You
from youdotcom.models import KnowledgeCompanyRow

with You(api_key_auth=os.getenv("YDC_API_KEY"), timeout_ms=60_000) as you:
    res = you.search(
        query="cloud infrastructure companies",
        knowledge={"mode": "pro", "count": 5},
    )

    companies = [
        row
        for card in res.results.knowledge or []
        if card.data
        for row in card.data.rows
        if isinstance(row, KnowledgeCompanyRow)
    ]
    for company in companies:
        print(company.name, company.industry, company.headcount)
```

## Fields

| Field | Type | Description |
| ----- | ---- | ----------- |
| `name` | *Optional[str]* | Registered company name. |
| `also_known_as` | *Optional[str]* | Alternate or trading names. |
| `status` | *Optional[str]* | Registry status, such as `Active`. |
| `company_type` | *Optional[str]* | Legal form, such as `Private` or `Private Limited Company`. |
| `description` | *Optional[str]* | Summary of what the company does. |
| `industry` | *Optional[str]* | Primary industry. |
| `tags` | *Optional[str]* | Keywords associated with the company. |
| `naics_codes` | *Optional[str]* | NAICS industry classification codes. |
| `sic_codes` | *Optional[str]* | SIC industry classification codes. |
| `headcount` | *Optional[str]* | Estimated employee count. |
| `headcount_range` | *Optional[str]* | Employee count band, such as `11-50` or `1001-5000`. |
| `funding_stage` | *Optional[str]* | Latest funding stage. |
| `total_raised` | *Optional[str]* | Total funding raised. |
| `funding_round_count` | *Optional[str]* | Number of recorded funding rounds. |
| `funding_rounds` | *Optional[List[Dict[str, Any]]]* | Recorded funding rounds, one entry per round. |
| `established` | *Optional[str]* | Founding or incorporation year or date. |
| `ticker` | *Optional[str]* | Stock ticker, if public. |
| `location` | *Optional[str]* | City, region, and country. |
| `street_address` | *Optional[str]* | Street address. |
| `postcode` | *Optional[str]* | Postal code. |
| `metro` | *Optional[str]* | Metropolitan area. |
| `website` | *Optional[str]* | Primary website domain. |
| `other_domains` | *Optional[str]* | Additional domains associated with the company. |
| `linkedin_url` | *Optional[str]* | LinkedIn company page URL. |
| `twitter_url` | *Optional[str]* | X / Twitter profile URL. |
| `facebook_url` | *Optional[str]* | Facebook page URL. |
| `is_enrichable` | *Optional[Dict[str, bool]]* | Flags for additional company fields available through `POST /v1/enrich`. |
| `enrich_company_id` | *Optional[str]* | Identifier for this company record (`co_...`). Pass to `POST /v1/enrich` to retrieve additional company fields. |
