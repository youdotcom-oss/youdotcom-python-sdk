# Knowledge

Legacy string spelling for standard-mode knowledge results. New integrations
can use [KnowledgeConfig](../models/knowledgeconfig.md) with `mode: "standard"`
or `mode: "pro"`.

## Example Usage

```python
from youdotcom.models import Knowledge

value = Knowledge.CORE
```


## Values

| Name   | Value |
| ------ | ----- |
| `CORE` | core  |

## Notes

`Knowledge.CORE` remains compatible with existing callers and returns the same
results as `{"mode": "standard"}`. It is still the SDK's injected default.
Use [KnowledgeMode](../models/knowledgemode.md) and
[KnowledgeConfig](../models/knowledgeconfig.md) for the object form.
