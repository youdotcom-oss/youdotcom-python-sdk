# KnowledgePersonRow

A person record in a `type: people` knowledge card. Empty fields are omitted by the API, so every field is optional.

Search never returns people's contact values. `is_enrichable` indicates which contact fields are on file, and `enrich_person_id` identifies the record for `POST /v1/enrich`.

## Example Usage

```python
import os
from youdotcom import You
from youdotcom.models import KnowledgePersonRow

with You(api_key_auth=os.getenv("YDC_API_KEY"), timeout_ms=60_000) as you:
    res = you.search(
        query="engineers at Stripe",
        knowledge={"mode": "pro", "count": 5},
    )

    people = [
        row
        for card in res.results.knowledge or []
        if card.data
        for row in card.data.rows
        if isinstance(row, KnowledgePersonRow)
    ]
    for person in people:
        print(person.name, person.title, person.employer)
```

## Fields

| Field | Type | Description |
| ----- | ---- | ----------- |
| `name` | *Optional[str]* | Full name. |
| `description` | *Optional[str]* | Short bio. |
| `title` | *Optional[str]* | Current job title. |
| `department` | *Optional[str]* | Department for the current role. |
| `sub_role` | *Optional[str]* | Sub-role classification. |
| `business_area` | *Optional[str]* | Broader business area for the current role. |
| `seniority` | *Optional[str]* | Seniority level, such as `Senior`, `Director`, or `CXO`. |
| `occupation` | *Optional[str]* | Standardized occupation classification. |
| `employer` | *Optional[str]* | Current employer. |
| `in_role_since` | *Optional[str]* | Start date of the current role (`YYYY` or `YYYY-MM`). |
| `job_summary` | *Optional[str]* | Summary of the current role. |
| `job_verified_on` | *Optional[str]* | Date the current role was last verified (`YYYY-MM-DD`). |
| `skills` | *Optional[str]* | Listed skills, separated by semicolons. |
| `industry` | *Optional[str]* | Industry the person works in. |
| `location` | *Optional[str]* | City, region, and country. |
| `metro` | *Optional[str]* | Metropolitan area. |
| `linkedin_url` | *Optional[str]* | LinkedIn profile URL. |
| `twitter_url` | *Optional[str]* | X / Twitter profile URL. |
| `github_url` | *Optional[str]* | GitHub profile URL. |
| `experience` | *Optional[List[Dict[str, Any]]]* | Work history, one entry per role. |
| `education` | *Optional[List[Dict[str, Any]]]* | Education history, one entry per school. |
| `registry_seats` | *Optional[List[Dict[str, Any]]]* | Roles in official company registries, such as director seats. |
| `is_enrichable` | *Optional[Dict[str, bool]]* | Flags for contact fields available through `POST /v1/enrich`. Contact values are never returned by search. |
| `enrich_person_id` | *Optional[str]* | Identifier for this person record (`pe_...`). Pass to `POST /v1/enrich` to retrieve available contact values. |
