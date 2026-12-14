# KnowledgeListData

Structured list payload returned on `type: people` and `type: companies` results in `pro` mode. It is omitted on `type: answer` results.

Rows are typed as `KnowledgePersonRow` or `KnowledgeCompanyRow`. Empty fields are omitted by the API, so most row fields are optional.

## Example Usage

```python
import os
from youdotcom import You

with You(api_key_auth=os.getenv("YDC_API_KEY"), timeout_ms=60_000) as you:
    res = you.search(
        query="engineers at Stripe",
        knowledge={"mode": "pro", "count": 5},
    )

    for card in res.results.knowledge or []:
        if card.data:
            print(card.data.enrich_list_id)
            print(len(card.data.rows), card.data.total_rows, card.data.truncated)
            for row in card.data.rows:
                print(row.name)
```

## Fields

| Field | Type | Required | Description |
| ----- | ---- | -------- | ----------- |
| `enrich_list_id` | *Optional[str]* | :heavy_minus_sign: | Identifier for this list (`pl_...` or `cl_...`). Not supported by `/v1/enrich`. |
| `rows` | List[Union[[models.KnowledgePersonRow](../models/knowledgepersonrow.md), [models.KnowledgeCompanyRow](../models/knowledgecompanyrow.md)]] | :heavy_check_mark: | Matching person or company records, up to `knowledge.count`. |
| `total_rows` | *Optional[int]* | :heavy_minus_sign: | Total number of records in the full list. |
| `truncated` | *Optional[bool]* | :heavy_minus_sign: | `true` when the full list contains more records than were returned in `rows`. |

## Notes

`enrich_list_id` identifies the list itself and is not accepted by `POST /v1/enrich`. Use a row's `enrich_person_id` or `enrich_company_id` for that endpoint.
