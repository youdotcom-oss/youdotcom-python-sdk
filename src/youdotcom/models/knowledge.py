

from __future__ import annotations
from enum import Enum
from typing import Any, Dict, List, Literal, Optional, Union

from pydantic import ConfigDict, Field, model_serializer
from typing_extensions import NotRequired, TypedDict

from youdotcom.types import BaseModel


class Knowledge(str, Enum):
    r"""Legacy string spelling of standard-mode knowledge results."""

    CORE = "core"


class KnowledgeMode(str, Enum):
    r"""Selects the knowledge retrieval mode."""

    STANDARD = "standard"
    PRO = "pro"


KnowledgeModeValue = Union[KnowledgeMode, Literal["standard", "pro"]]


class KnowledgeConfigTypedDict(TypedDict):
    r"""Requests knowledge results alongside web search."""

    mode: KnowledgeModeValue
    r"""`standard` returns licensed-data answers. `pro` also returns structured people and company lists."""
    count: NotRequired[int]
    r"""Maximum rows per people or companies card, from 1 to 25. Applies only in `pro` mode; defaults to 10."""


class _KnowledgeBase(BaseModel):
    @model_serializer(mode="wrap")
    def _serialize(self, handler):  # type: ignore[no-untyped-def]
        serialized = handler(self)
        return {k: v for k, v in serialized.items() if v is not None}


class _StrictKnowledgeBase(_KnowledgeBase):
    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
        protected_namespaces=(),
        extra="forbid",
    )


class KnowledgeConfig(_StrictKnowledgeBase):
    r"""Requests knowledge results alongside web search."""

    mode: KnowledgeMode
    r"""`standard` returns licensed-data answers. `pro` also returns structured people and company lists."""
    count: Optional[int] = Field(default=None, ge=1, le=25)
    r"""Maximum rows per people or companies card, from 1 to 25. Applies only in `pro` mode; defaults to 10."""


class KnowledgePersonRowTypedDict(TypedDict):
    r"""A person record in a `type: people` knowledge card."""

    name: NotRequired[str]
    r"""Full name."""
    description: NotRequired[str]
    r"""Short bio."""
    title: NotRequired[str]
    r"""Current job title."""
    department: NotRequired[str]
    r"""Department for the current role."""
    sub_role: NotRequired[str]
    r"""Sub-role classification."""
    business_area: NotRequired[str]
    r"""Broader business area for the current role."""
    seniority: NotRequired[str]
    r"""Seniority level, such as `Senior`, `Director`, or `CXO`."""
    occupation: NotRequired[str]
    r"""Standardized occupation classification."""
    employer: NotRequired[str]
    r"""Current employer."""
    in_role_since: NotRequired[str]
    r"""Start date of the current role (`YYYY` or `YYYY-MM`)."""
    job_summary: NotRequired[str]
    r"""Summary of the current role."""
    job_verified_on: NotRequired[str]
    r"""Date the current role was last verified (`YYYY-MM-DD`)."""
    skills: NotRequired[str]
    r"""Listed skills, separated by semicolons."""
    industry: NotRequired[str]
    r"""Industry the person works in."""
    location: NotRequired[str]
    r"""City, region, and country."""
    metro: NotRequired[str]
    r"""Metropolitan area."""
    linkedin_url: NotRequired[str]
    r"""LinkedIn profile URL."""
    twitter_url: NotRequired[str]
    r"""X / Twitter profile URL."""
    github_url: NotRequired[str]
    r"""GitHub profile URL."""
    experience: NotRequired[List[Dict[str, Any]]]
    r"""Work history, one entry per role."""
    education: NotRequired[List[Dict[str, Any]]]
    r"""Education history, one entry per school."""
    registry_seats: NotRequired[List[Dict[str, Any]]]
    r"""Roles in official company registries, such as director seats."""
    is_enrichable: NotRequired[Dict[str, bool]]
    r"""Flags for contact fields available through `POST /v1/enrich`. Contact values are never returned by search."""
    enrich_person_id: NotRequired[str]
    r"""Identifier for this person record (`pe_...`). Pass to `POST /v1/enrich` to retrieve available contact values."""


class KnowledgePersonRow(_KnowledgeBase):
    r"""A person record in a `type: people` knowledge card."""

    name: Optional[str] = None
    r"""Full name."""
    description: Optional[str] = None
    r"""Short bio."""
    title: Optional[str] = None
    r"""Current job title."""
    department: Optional[str] = None
    r"""Department for the current role."""
    sub_role: Optional[str] = None
    r"""Sub-role classification."""
    business_area: Optional[str] = None
    r"""Broader business area for the current role."""
    seniority: Optional[str] = None
    r"""Seniority level, such as `Senior`, `Director`, or `CXO`."""
    occupation: Optional[str] = None
    r"""Standardized occupation classification."""
    employer: Optional[str] = None
    r"""Current employer."""
    in_role_since: Optional[str] = None
    r"""Start date of the current role (`YYYY` or `YYYY-MM`)."""
    job_summary: Optional[str] = None
    r"""Summary of the current role."""
    job_verified_on: Optional[str] = None
    r"""Date the current role was last verified (`YYYY-MM-DD`)."""
    skills: Optional[str] = None
    r"""Listed skills, separated by semicolons."""
    industry: Optional[str] = None
    r"""Industry the person works in."""
    location: Optional[str] = None
    r"""City, region, and country."""
    metro: Optional[str] = None
    r"""Metropolitan area."""
    linkedin_url: Optional[str] = None
    r"""LinkedIn profile URL."""
    twitter_url: Optional[str] = None
    r"""X / Twitter profile URL."""
    github_url: Optional[str] = None
    r"""GitHub profile URL."""
    experience: Optional[List[Dict[str, Any]]] = None
    r"""Work history, one entry per role."""
    education: Optional[List[Dict[str, Any]]] = None
    r"""Education history, one entry per school."""
    registry_seats: Optional[List[Dict[str, Any]]] = None
    r"""Roles in official company registries, such as director seats."""
    is_enrichable: Optional[Dict[str, bool]] = None
    r"""Flags for contact fields available through `POST /v1/enrich`. Contact values are never returned by search."""
    enrich_person_id: Optional[str] = None
    r"""Identifier for this person record (`pe_...`). Pass to `POST /v1/enrich` to retrieve available contact values."""


class KnowledgeCompanyRowTypedDict(TypedDict):
    r"""A company record in a `type: companies` knowledge card."""

    name: NotRequired[str]
    r"""Registered company name."""
    also_known_as: NotRequired[str]
    r"""Alternate or trading names."""
    status: NotRequired[str]
    r"""Registry status, such as `Active`."""
    company_type: NotRequired[str]
    r"""Legal form, such as `Private` or `Private Limited Company`."""
    description: NotRequired[str]
    r"""Summary of what the company does."""
    industry: NotRequired[str]
    r"""Primary industry."""
    tags: NotRequired[str]
    r"""Keywords associated with the company."""
    naics_codes: NotRequired[str]
    r"""NAICS industry classification codes."""
    sic_codes: NotRequired[str]
    r"""SIC industry classification codes."""
    headcount: NotRequired[str]
    r"""Estimated employee count."""
    headcount_range: NotRequired[str]
    r"""Employee count band, such as `11-50` or `1001-5000`."""
    funding_stage: NotRequired[str]
    r"""Latest funding stage."""
    total_raised: NotRequired[str]
    r"""Total funding raised."""
    funding_round_count: NotRequired[str]
    r"""Number of recorded funding rounds."""
    funding_rounds: NotRequired[List[Dict[str, Any]]]
    r"""Recorded funding rounds, one entry per round."""
    established: NotRequired[str]
    r"""Founding or incorporation year or date."""
    ticker: NotRequired[str]
    r"""Stock ticker, if public."""
    location: NotRequired[str]
    r"""City, region, and country."""
    street_address: NotRequired[str]
    r"""Street address."""
    postcode: NotRequired[str]
    r"""Postal code."""
    metro: NotRequired[str]
    r"""Metropolitan area."""
    website: NotRequired[str]
    r"""Primary website domain."""
    other_domains: NotRequired[str]
    r"""Additional domains associated with the company."""
    linkedin_url: NotRequired[str]
    r"""LinkedIn company page URL."""
    twitter_url: NotRequired[str]
    r"""X / Twitter profile URL."""
    facebook_url: NotRequired[str]
    r"""Facebook page URL."""
    is_enrichable: NotRequired[Dict[str, bool]]
    r"""Flags for additional company fields available through `POST /v1/enrich`."""
    enrich_company_id: NotRequired[str]
    r"""Identifier for this company record (`co_...`). Pass to `POST /v1/enrich` to retrieve additional company fields."""


class KnowledgeCompanyRow(_KnowledgeBase):
    r"""A company record in a `type: companies` knowledge card."""

    name: Optional[str] = None
    r"""Registered company name."""
    also_known_as: Optional[str] = None
    r"""Alternate or trading names."""
    status: Optional[str] = None
    r"""Registry status, such as `Active`."""
    company_type: Optional[str] = None
    r"""Legal form, such as `Private` or `Private Limited Company`."""
    description: Optional[str] = None
    r"""Summary of what the company does."""
    industry: Optional[str] = None
    r"""Primary industry."""
    tags: Optional[str] = None
    r"""Keywords associated with the company."""
    naics_codes: Optional[str] = None
    r"""NAICS industry classification codes."""
    sic_codes: Optional[str] = None
    r"""SIC industry classification codes."""
    headcount: Optional[str] = None
    r"""Estimated employee count."""
    headcount_range: Optional[str] = None
    r"""Employee count band, such as `11-50` or `1001-5000`."""
    funding_stage: Optional[str] = None
    r"""Latest funding stage."""
    total_raised: Optional[str] = None
    r"""Total funding raised."""
    funding_round_count: Optional[str] = None
    r"""Number of recorded funding rounds."""
    funding_rounds: Optional[List[Dict[str, Any]]] = None
    r"""Recorded funding rounds, one entry per round."""
    established: Optional[str] = None
    r"""Founding or incorporation year or date."""
    ticker: Optional[str] = None
    r"""Stock ticker, if public."""
    location: Optional[str] = None
    r"""City, region, and country."""
    street_address: Optional[str] = None
    r"""Street address."""
    postcode: Optional[str] = None
    r"""Postal code."""
    metro: Optional[str] = None
    r"""Metropolitan area."""
    website: Optional[str] = None
    r"""Primary website domain."""
    other_domains: Optional[str] = None
    r"""Additional domains associated with the company."""
    linkedin_url: Optional[str] = None
    r"""LinkedIn company page URL."""
    twitter_url: Optional[str] = None
    r"""X / Twitter profile URL."""
    facebook_url: Optional[str] = None
    r"""Facebook page URL."""
    is_enrichable: Optional[Dict[str, bool]] = None
    r"""Flags for additional company fields available through `POST /v1/enrich`."""
    enrich_company_id: Optional[str] = None
    r"""Identifier for this company record (`co_...`). Pass to `POST /v1/enrich` to retrieve additional company fields."""


class KnowledgeListDataTypedDict(TypedDict):
    r"""Structured list payload on `type: people` and `type: companies` cards."""

    enrich_list_id: NotRequired[str]
    r"""Identifier for this list (`pl_...` or `cl_...`). Not supported by `/v1/enrich`."""
    rows: List[Union[KnowledgePersonRowTypedDict, KnowledgeCompanyRowTypedDict]]
    r"""Matching person or company records, up to `knowledge.count`."""
    total_rows: NotRequired[int]
    r"""Total number of records in the full list."""
    truncated: NotRequired[bool]
    r"""`true` when the full list contains more records than were returned in `rows`."""


class KnowledgeListData(_KnowledgeBase):
    r"""Structured list payload on `type: people` and `type: companies` cards."""

    enrich_list_id: Optional[str] = None
    r"""Identifier for this list (`pl_...` or `cl_...`). Not supported by `/v1/enrich`."""
    rows: List[Union[KnowledgePersonRow, KnowledgeCompanyRow]]
    r"""Matching person or company records, up to `knowledge.count`."""
    total_rows: Optional[int] = None
    r"""Total number of records in the full list."""
    truncated: Optional[bool] = None
    r"""`true` when the full list contains more records than were returned in `rows`."""
