

from __future__ import annotations
from .knowledge import (
    KnowledgeCompanyRow,
    KnowledgeListData,
    KnowledgeListDataTypedDict,
    KnowledgePersonRow,
)
from .knowledgeattribution import KnowledgeAttribution, KnowledgeAttributionTypedDict
from pydantic import model_serializer, model_validator
from typing import Any, List, Optional, Union
from typing_extensions import NotRequired, TypedDict
from youdotcom.types import BaseModel, UNSET_SENTINEL


class KnowledgeResultTypedDict(TypedDict):
    r"""A single knowledge result. `type` identifies the kind of result and determines which fields it populates. `type`, `title`, and `attribution` are required on every kind.

    For `type: answer`, `description` is required. For `type: people` and `type: companies` in `pro` mode, `data` contains structured rows. `as_of` is optional.
    """

    type: str
    r"""The kind of knowledge result retrieved: `answer` for prose answers, or `people` and `companies` for structured lists returned in `pro` mode. Ignore a value you do not recognize rather than failing on it, since a new kind may populate a different set of fields."""
    title: str
    r"""The title of the knowledge result."""
    attribution: List[KnowledgeAttributionTypedDict]
    r"""Display credit for the data behind the result. These are credits rather than citations: each entry names a provider and carries no URL."""
    description: NotRequired[str]
    r"""Description of the knowledge result, drawn from proprietary licensed data. Required on `type: answer` results; omitted on `type: people` and `type: companies` results."""
    data: NotRequired[KnowledgeListDataTypedDict]
    r"""Structured list payload returned on `type: people` and `type: companies` results in `pro` mode. Omitted on `type: answer` results."""
    as_of: NotRequired[str]
    r"""The date the result's underlying data covers, as `YYYY-MM-DD`. Optional, and omitted when the provider reports no date."""


class KnowledgeResult(BaseModel):
    r"""A single knowledge result. `type` identifies the kind of result and determines which fields it populates. `type`, `title`, and `attribution` are required on every kind.

    For `type: answer`, `description` is required. For `type: people` and `type: companies` in `pro` mode, `data` contains structured rows. `as_of` is optional.
    """

    type: str
    r"""The kind of knowledge result retrieved: `answer` for prose answers, or `people` and `companies` for structured lists returned in `pro` mode. Ignore a value you do not recognize rather than failing on it, since a new kind may populate a different set of fields."""

    title: str
    r"""The title of the knowledge result."""

    attribution: List[KnowledgeAttribution]
    r"""Display credit for the data behind the result. These are credits rather than citations: each entry names a provider and carries no URL."""

    description: Optional[str] = None
    r"""Description of the knowledge result, drawn from proprietary licensed data. Required on `type: answer` results; omitted on `type: people` and `type: companies` results."""

    data: Optional[KnowledgeListData] = None
    r"""Structured list payload returned on `type: people` and `type: companies` results in `pro` mode. Omitted on `type: answer` results."""

    as_of: Optional[str] = None
    r"""The date the result's underlying data covers, as `YYYY-MM-DD`. Optional, and omitted when the provider reports no date."""

    @model_validator(mode="before")
    @classmethod
    def _use_card_type_for_rows(cls, value: Any) -> Any:
        """Use the card discriminator because sparse rows have no unique keys."""
        if not isinstance(value, dict):
            return value
        card_type: Optional[str] = value.get("type")
        data = value.get("data")
        if not isinstance(data, dict) or not isinstance(data.get("rows"), list):
            return value
        rows: List[Union[KnowledgePersonRow, KnowledgeCompanyRow]]
        if card_type == "people":
            rows = [KnowledgePersonRow.model_validate(row) for row in data["rows"]]
        elif card_type == "companies":
            rows = [KnowledgeCompanyRow.model_validate(row) for row in data["rows"]]
        else:
            return value
        return {**value, "data": {**data, "rows": rows}}

    @model_serializer(mode="wrap")
    def serialize_model(self, handler):
        optional_fields = set(["description", "data", "as_of"])
        serialized = handler(self)
        m = {}

        for n, f in type(self).model_fields.items():
            k = f.alias or n
            val = serialized.get(k, serialized.get(n))

            if val != UNSET_SENTINEL:
                if val is not None or k not in optional_fields:
                    m[k] = val

        return m
