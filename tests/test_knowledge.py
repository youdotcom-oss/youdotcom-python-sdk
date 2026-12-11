"""Tests for the ``knowledge`` parameter and knowledge results on ``you.search``.

Locks the contract for the Knowledge launch (``POST /v1/search``):

- ``knowledge`` accepts ``{"mode": "standard" | "pro", "count": 1-25}``
  and the legacy ``"core"`` string. Unknown keys and invalid counts or modes
  raise locally, mirroring the server's ``422``.
- String values and object modes are normalized to lowercase. The parameter is
  on by default: an omitted ``knowledge`` sends ``"core"``, and an explicit
  ``None`` omits the key.
- ``results.knowledge`` is a list of ``KnowledgeResult``. ``type``, ``title``,
  and ``attribution`` are always present; ``description``, ``data``, and
  ``as_of`` are optional. Pro-mode people and company cards carry typed rows
  under ``data``.
- The ``results.knowledge`` key is omitted entirely when no knowledge results
  are relevant, so the parsed attribute is ``None`` rather than ``[]``.
- ``KnowledgeResult.type`` is modeled as a plain string: an unrecognized value
  parses instead of raising, since a new kind may arrive later.
"""

import json
from contextlib import asynccontextmanager, contextmanager
from copy import deepcopy

import httpx
import pytest
from pydantic import ValidationError

from youdotcom import You, models
from youdotcom.models import Knowledge, KnowledgeAttribution, KnowledgeResult


@contextmanager
def _capture(response_body: dict):
    """Yield ``(You, captured)`` over a mock transport returning ``response_body``."""
    captured: dict = {}

    def handler(request):
        captured["body"] = json.loads(request.content)
        return httpx.Response(
            200,
            headers={"content-type": "application/json"},
            content=json.dumps(response_body),
        )

    client = httpx.Client(transport=httpx.MockTransport(handler))
    try:
        with You(api_key_auth="k", server_url="http://mock.local", client=client) as you:
            yield you, captured
    finally:
        client.close()


_EMPTY = {"results": {"web": []}, "metadata": {"query": "q"}}


@asynccontextmanager
async def _acapture(response_body: dict):
    """Async twin of ``_capture``: yield ``(You, captured)`` over a mock transport.

    Owns the ``AsyncClient`` lifetime so a caller cannot leak the transport,
    which the suite treats as a failure (ResourceWarning-as-error).
    """
    captured: dict = {}

    def handler(request):
        captured["body"] = json.loads(request.content)
        return httpx.Response(
            200,
            headers={"content-type": "application/json"},
            content=json.dumps(response_body),
        )

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    try:
        async with You(
            api_key_auth="k", server_url="http://mock.local", async_client=client
        ) as you:
            yield you, captured
    finally:
        await client.aclose()


def _search_body(**kwargs) -> dict:
    """Run one synchronous search; return the JSON body that went over the wire."""
    with _capture(_EMPTY) as (you, captured):
        you.search(query="q", **kwargs)
    return captured["body"]


def _parse(results: dict) -> models.SearchResponse:
    """Parse a ``results`` mapping through the response model."""
    return models.SearchResponse.model_validate(
        {"results": results, "metadata": {"query": "q"}}
    )


# A knowledge result shaped like what prod returns today.
_ANSWER = {
    "type": "answer",
    "title": "Paris is the capital of France",
    "description": "Paris has been the capital of France since the 10th century.",
    "as_of": "2026-09-01",
    "attribution": [
        {
            "name": "Encyclopedia Britannica",
            "source_description": "General knowledge",
        }
    ],
}


# ---------------------------------------------------------------------------
# Enum contract
# ---------------------------------------------------------------------------


class TestKnowledgeEnum:
    def test_core_member(self):
        assert Knowledge.CORE.value == "core"

    def test_core_is_the_only_legacy_enum_member(self):
        """Object modes live on ``KnowledgeConfig``; ``Knowledge`` keeps only
        the legacy string value so existing callers remain compatible."""
        assert [m.value for m in Knowledge] == ["core"]


# ---------------------------------------------------------------------------
# Request wiring
# ---------------------------------------------------------------------------


class TestKnowledgeRequest:
    def test_knowledge_lands_on_wire(self):
        assert _search_body(knowledge="core")["knowledge"] == "core"

    def test_knowledge_lowercased(self):
        assert _search_body(knowledge="CORE")["knowledge"] == "core"

    def test_knowledge_pro_object_lands_on_wire(self):
        assert _search_body(knowledge={"mode": "pro", "count": 3})["knowledge"] == {
            "mode": "pro",
            "count": 3,
        }

    def test_knowledge_config_mode_lowercased(self):
        assert _search_body(knowledge={"mode": "STANDARD"})["knowledge"] == {
            "mode": "standard"
        }

    def test_knowledge_accepts_config_instance(self):
        config = models.KnowledgeConfig(mode=models.KnowledgeMode.PRO, count=3)
        assert _search_body(knowledge=config)["knowledge"] == {
            "mode": "pro",
            "count": 3,
        }

    @pytest.mark.parametrize("count", [0, 26])
    def test_knowledge_count_outside_bounds_raises_locally(self, count):
        with pytest.raises(ValidationError):
            _search_body(knowledge={"mode": "pro", "count": count})

    def test_knowledge_config_rejects_unknown_keys(self):
        with pytest.raises(ValidationError):
            _search_body(knowledge={"mode": "standard", "unknown": True})

    def test_knowledge_accepts_enum_instance(self):
        assert _search_body(knowledge=Knowledge.CORE)["knowledge"] == "core"

    def test_knowledge_omitted_flips_to_core(self):
        """Omitted ``knowledge`` flips to ``"core"``; explicit
        ``None`` is the off opt-out."""
        assert _search_body()["knowledge"] == "core"

    def test_knowledge_none_sends_no_key(self):
        assert "knowledge" not in _search_body(knowledge=None)

    def test_knowledge_does_not_disturb_neighbours(self):
        body = _search_body(knowledge="core", count=5, safesearch="off")
        assert body["knowledge"] == "core"
        assert body["count"] == 5
        assert body["safesearch"] == "off"

    def test_request_body_model_serializes_enum(self):
        body = models.SearchRequestBody(query="q", knowledge=Knowledge.CORE)
        assert body.model_dump(mode="json")["knowledge"] == "core"

    def test_invalid_value_raises_locally(self):
        """``knowledge`` is enum-typed on the request body, so a value the API
        would reject with ``422`` raises ``ValidationError`` before any
        request is sent -- the same local-mirrors-server pattern as
        ``extraction``."""
        with pytest.raises(ValidationError):
            _search_body(knowledge="not-a-real-value")


_PEOPLE = {
    "type": "people",
    "title": "Engineers at Example Corp",
    "attribution": [{"name": "Licensed people data"}],
    "data": {
        "enrich_list_id": "pl_example",
        "rows": [
            {
                "name": "Ada Lovelace",
                "title": "Engineer",
                "employer": "Example Corp",
                "experience": [
                    {"employer": "Example Corp", "title": "Engineer", "is_current": True}
                ],
                "is_enrichable": {"work_email": True},
                "enrich_person_id": "pe_example",
            }
        ],
        "total_rows": 1,
        "truncated": False,
    },
}


_COMPANIES = {
    "type": "companies",
    "title": "Cloud infrastructure companies",
    "attribution": [{"name": "Licensed company data"}],
    "data": {
        "enrich_list_id": "cl_example",
        "rows": [
            {
                "name": "Example Corp",
                "industry": "Software development",
                "headcount": "250",
                "funding_rounds": [
                    {
                        "date": "2026-01-01",
                        "stage": "Series C",
                        "amount": 85000000.0,
                        "currency": "usd",
                    }
                ],
                "is_enrichable": {"estimated_revenue": True},
                "enrich_company_id": "co_example",
            }
        ],
        "total_rows": 1,
        "truncated": False,
    },
}


# ---------------------------------------------------------------------------
# Response parsing
# ---------------------------------------------------------------------------


class TestKnowledgeResponse:
    def test_parses_full_answer(self):
        resp = _parse({"knowledge": [_ANSWER]})
        assert resp.results.knowledge is not None
        kr = resp.results.knowledge[0]
        assert kr.type == "answer"
        assert kr.title == "Paris is the capital of France"
        assert kr.description.startswith("Paris has been")
        assert kr.as_of == "2026-09-01"
        assert kr.attribution[0].name == "Encyclopedia Britannica"
        assert kr.attribution[0].source_description == "General knowledge"

    def test_parses_pro_people_data(self):
        card = _parse({"knowledge": [_PEOPLE]}).results.knowledge[0]
        assert card.type == "people"
        assert card.data is not None
        assert card.data.enrich_list_id == "pl_example"
        assert card.data.total_rows == 1
        assert card.data.truncated is False
        row = card.data.rows[0]
        assert isinstance(row, models.KnowledgePersonRow)
        assert row.name == "Ada Lovelace"
        assert row.employer == "Example Corp"
        assert row.experience[0]["is_current"] is True
        assert row.is_enrichable == {"work_email": True}
        assert row.enrich_person_id == "pe_example"

    def test_parses_pro_company_data(self):
        card = _parse({"knowledge": [_COMPANIES]}).results.knowledge[0]
        assert card.type == "companies"
        assert card.data is not None
        row = card.data.rows[0]
        assert isinstance(row, models.KnowledgeCompanyRow)
        assert row.name == "Example Corp"
        assert row.headcount == "250"
        assert row.funding_rounds[0]["stage"] == "Series C"
        assert row.is_enrichable == {"estimated_revenue": True}
        assert row.enrich_company_id == "co_example"

    def test_unknown_response_fields_are_tolerated(self):
        people = deepcopy(_PEOPLE)
        people["data"]["future_envelope"] = "ignored"
        people["data"]["rows"][0]["future_person"] = "ignored"
        companies = deepcopy(_COMPANIES)
        companies["data"]["rows"][0]["future_company"] = "ignored"

        cards = _parse({"knowledge": [people, companies]}).results.knowledge

        assert cards[0].data.rows[0].name == "Ada Lovelace"
        assert cards[1].data.rows[0].name == "Example Corp"

    def test_company_card_type_disambiguates_sparse_rows(self):
        card = KnowledgeResult.model_validate(
            {
                "type": "companies",
                "title": "Example Corp",
                "attribution": [{"name": "Licensed company data"}],
                "data": {"rows": [{"name": "Example Corp"}]},
            }
        )
        assert isinstance(card.data.rows[0], models.KnowledgeCompanyRow)

    def test_optional_fields_default_to_none(self):
        kr = KnowledgeResult.model_validate(
            {"type": "answer", "title": "t", "attribution": [{"name": "n"}]}
        )
        assert kr.description is None
        assert kr.data is None
        assert kr.as_of is None
        assert kr.attribution[0].source_description is None

    def test_optional_fields_omitted_on_round_trip(self):
        """Absent optionals stay absent rather than serializing as null."""
        kr = KnowledgeResult.model_validate(
            {"type": "answer", "title": "t", "description": "d", "attribution": [{"name": "n"}]}
        )
        dumped = kr.model_dump(mode="json")
        assert dumped == {
            "type": "answer",
            "title": "t",
            "attribution": [{"name": "n"}],
            "description": "d",
        }

    def test_attribution_omits_absent_source_description(self):
        dumped = KnowledgeAttribution(name="n").model_dump(mode="json")
        assert dumped == {"name": "n"}

    def test_unknown_type_parses(self):
        """Forward compat: the spec says to ignore an unrecognized ``type``
        rather than fail, since a new kind may populate different fields."""
        kr = KnowledgeResult.model_validate(
            {"type": "some_future_kind", "title": "t", "attribution": [{"name": "n"}]}
        )
        assert kr.type == "some_future_kind"

    def test_missing_knowledge_key_is_none(self):
        """Prod omits ``results.knowledge`` when nothing is relevant."""
        assert _parse({"web": []}).results.knowledge is None

    def test_multiple_results_preserved(self):
        resp = _parse({"knowledge": [_ANSWER, {**_ANSWER, "title": "second"}]})
        assert [r.title for r in resp.results.knowledge] == [
            "Paris is the capital of France",
            "second",
        ]

    def test_knowledge_alongside_news(self):
        resp = _parse({"knowledge": [_ANSWER], "news": []})
        assert resp.results.knowledge is not None
        assert resp.results.news == []


# ---------------------------------------------------------------------------
# End to end through the SDK
# ---------------------------------------------------------------------------


class TestKnowledgeEndToEnd:
    def test_search_returns_parsed_knowledge(self):
        with _capture({"results": {"knowledge": [_ANSWER]}}) as (you, captured):
            resp = you.search(query="what is the capital of France", knowledge="core")
        assert captured["body"]["knowledge"] == "core"
        assert resp.results.knowledge[0].title == "Paris is the capital of France"


# ---------------------------------------------------------------------------
# Async + deprecated-spelling parity
# ---------------------------------------------------------------------------


class TestKnowledgeParity:
    @pytest.mark.asyncio
    async def test_search_async_sends_knowledge(self):
        async with _acapture({"results": {"knowledge": [_ANSWER]}}) as (you, captured):
            resp = await you.search_async(query="q", knowledge="core")

        assert captured["body"]["knowledge"] == "core"
        assert resp.results.knowledge[0].type == "answer"

    def test_deprecated_unified_passes_knowledge(self):
        with _capture(_EMPTY) as (you, captured):
            with pytest.warns(DeprecationWarning):
                you.search.unified(query="q", knowledge="core")
        assert captured["body"]["knowledge"] == "core"

    @pytest.mark.asyncio
    async def test_deprecated_unified_async_passes_knowledge(self):
        async with _acapture(_EMPTY) as (you, captured):
            with pytest.warns(DeprecationWarning):
                await you.search.unified_async(query="q", knowledge="core")

        assert captured["body"]["knowledge"] == "core"
