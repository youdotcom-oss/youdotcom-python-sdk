# KnowledgeMode

Selects the knowledge retrieval mode on [KnowledgeConfig](../models/knowledgeconfig.md).

## Example Usage

```python
from youdotcom.models import KnowledgeConfig, KnowledgeMode

standard = KnowledgeConfig(mode=KnowledgeMode.STANDARD)
pro = KnowledgeConfig(mode=KnowledgeMode.PRO, count=5)
```

## Values

| Name | Value | Description |
| ---- | ----- | ----------- |
| `STANDARD` | standard | Returns licensed-data answers across markets, financials, macroeconomics, sports, politics, and weather. |
| `PRO` | pro | Returns standard answers and can add structured `people` and `companies` list cards. |
