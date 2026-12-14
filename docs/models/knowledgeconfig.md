# KnowledgeConfig

The object form of `knowledge` on `POST /v1/search`. `mode` is required. Standard mode returns licensed-data answers; pro mode can also return structured `people` and `companies` cards.

The optional `count` controls rows per people or companies card (1–25, default 10). Unknown keys, modes, and out-of-range counts raise `ValidationError` locally, mirroring the server's `422`.

The legacy `knowledge="core"` string still works and matches `{"mode": "standard"}`. The SDK default is unchanged.

## Example Usage

```python
import os
from youdotcom import You
from youdotcom.models import KnowledgeConfig, KnowledgeMode

with You(api_key_auth=os.getenv("YDC_API_KEY"), timeout_ms=60_000) as you:
    # Dict form, matching KnowledgeConfigTypedDict.
    standard = you.search(
        query="Nvidia latest quarterly revenue",
        knowledge={"mode": "standard"},
    )

    # Model form, with at most five rows per people or companies card.
    pro = you.search(
        query="engineers at Stripe",
        knowledge=KnowledgeConfig(mode=KnowledgeMode.PRO, count=5),
    )

    for card in pro.results.knowledge or []:
        print(card.type, card.title)
        if card.data:
            print(len(card.data.rows), card.data.total_rows)
```

## Fields

| Field | Type | Required | Description |
| ----- | ---- | -------- | ----------- |
| `mode` | [models.KnowledgeMode](../models/knowledgemode.md) | :heavy_check_mark: | `standard` returns licensed-data answers. `pro` also returns structured people and company lists. |
| `count` | *Optional[int]* | :heavy_minus_sign: | Maximum rows per people or companies card, from 1 to 25. Applies only in `pro` mode; defaults to 10. |

## Notes

Pass either a `KnowledgeConfig` instance or a dict matching `KnowledgeConfigTypedDict`. Plain string modes are normalized to lowercase by `search()` and `search_async()`.
