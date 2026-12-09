#!/usr/bin/env python3
"""
API Example Calls for You.com Python SDK
Run this file to see interactive examples of all available API endpoints.

Setup Instructions:
-------------------
1. Create and activate a virtual environment:
   python3 -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\\Scripts\\activate

2. Install the package:
   pip install youdotcom

3. Run the script from the repo root:
   python examples/api-example-calls.py

   The script will prompt you to enter your API key at runtime.
"""

from typing import Optional
import getpass
import time
from youdotcom import You, errors
from youdotcom.models import (
    LiveCrawl,
    LiveCrawlFormats,
    ContentsFormats,
    Extraction,
    ExtractionFormat,
    ExtractionMode,
    ExtractionSource,
    ParseEffort,
    ResearchEffort,
    FinanceResearchEffort,
    FinanceResearchResponse,
    ResearchResponse,
    TaskResponse,
)

# Will be initialized with API key in main()
you: Optional[You] = None

def search_request():
    """
    Search API endpoint with the new ``extraction`` parameter (3.1.0+).

    ``extraction`` replaces the deprecated ``livecrawl`` / ``livecrawl_formats``
    pair. Two modes:

    * ``ExtractionMode.HIGHLIGHTS`` — query-relevant excerpts land in
      ``result.contents.highlights`` (lists excerpts, snippets are omitted).
    * ``ExtractionMode.FULL_PAGE`` — full content in
      ``result.contents.html`` / ``result.contents.markdown``.

    ``ExtractionSource`` (3.3.0+) selects where ``FULL_PAGE`` content comes
    from: ``BLEND`` (default) uses the cache when possible, ``FETCH`` always
    crawls live, ``CACHE`` is cache-only.

    ``highlights.total_max_tokens`` (3.6.0+) bounds the ``HIGHLIGHTS``
    budget across the whole response (1024-8192).
    """
    print("\n🚀 Running Search Request (extraction)...\n")

    assert you is not None, "SDK client not initialized"

    results = you.search(
        query="artificial intelligence in farming",
        count=1,
        extraction=Extraction(
            extraction_mode=ExtractionMode.FULL_PAGE,
            extraction_source=ExtractionSource.FETCH,
            full_page={"extraction_formats": [ExtractionFormat.MARKDOWN]},
        ),
    )

    print("Metadata:")
    print(results.metadata)

    print("\nWeb Results:")
    if results.results and results.results.web:
        for result in results.results.web:
            print(f"  - {result.title}")
            print(f"    URL: {result.url}")
            if result.contents and result.contents.markdown:
                preview = result.contents.markdown[:120].replace("\n", " ")
                print(f"    Markdown preview: {preview}...")
    else:
        print("No web results found")

    print("\nHighlight caps:")
    capped = you.search(
        query="artificial intelligence in farming",
        count=1,
        extraction={
            "extraction_mode": "highlights",
            "highlights": {"total_max_tokens": 4096},
        },
    )
    if capped.results and capped.results.web:
        for result in capped.results.web:
            n = len(result.contents.highlights) if result.contents and result.contents.highlights else 0
            print(f"  - {result.title}: {n} highlights")


def search_request_livecrawl_legacy():
    """
    Search API endpoint with the deprecated ``livecrawl`` form.

    Kept as a backward-compat demo. ``livecrawl`` / ``livecrawl_formats``
    continue to work on ``POST /v1/search`` but emit a ``DeprecationWarning``.
    Migrate to ``extraction`` (see ``search_request`` above).
    """
    print("\n🚀 Running Search Request (deprecated livecrawl)...\n")

    assert you is not None, "SDK client not initialized"

    results = you.search(
        query="artificial intelligence in farming",
        count=1,
        livecrawl=LiveCrawl.WEB,
        livecrawl_formats=[LiveCrawlFormats.MARKDOWN],
    )

    print("Web Results:")
    if results.results and results.results.web:
        web_urls = [result.url for result in results.results.web]
        print(web_urls)
    else:
        print("No web results found")


def content_request():
    """
    Contents API endpoint to fetch page content
    
    In 2.0.0, the Contents API now uses:
    - formats: Array of format types ('html', 'markdown')
    - crawl_timeout: Optional timeout between 1-60 seconds
    
    Note: The 'metadata' format is deprecated as of 3.4.0 and will be
    removed in a future major release.
    """
    print("\n🚀 Running Content Request...\n")

    assert you is not None, "SDK client not initialized"

    # Example 1: Get markdown content
    print("Example 1: Fetching markdown content...")
    results = you.contents(
        urls=["https://you.com"],
        formats=[ContentsFormats.MARKDOWN]
    )
    print(f"Received {len(results)} result(s)")
    for result in results:
        print(f"  URL: {result.url}")
        print(f"  Title: {result.title}")
        if result.markdown:
            print(f"  Markdown preview: {result.markdown[:100]}...")
    
    print("\n" + "-" * 40 + "\n")
    
    # Example 2: Get multiple formats (html + markdown)
    print("Example 2: Fetching HTML + Markdown...")
    results = you.contents(
        urls=["https://you.com"],
        formats=[ContentsFormats.HTML, ContentsFormats.MARKDOWN],
        crawl_timeout=30  # Optional: set custom timeout (1-60 seconds)
    )
    print(f"Received {len(results)} result(s)")
    for result in results:
        print(f"  URL: {result.url}")
        print(f"  Title: {result.title}")
        if result.html:
            print(f"  HTML preview: {result.html[:100]}...")
        if result.markdown:
            print(f"  Markdown preview: {result.markdown[:100]}...")
    
    print()


def research_request():
    """
    Research API endpoint for comprehensive, multi-step research answers
    """
    print("\n🚀 Running Research Request...\n")

    assert you is not None, "SDK client not initialized"

    res = you.research(
        input="Which global cities improved air quality the most over the past 10 years, and what measurable actions contributed?",
        research_effort=ResearchEffort.STANDARD,
    )

    assert isinstance(res, ResearchResponse)
    print("Research Answer:")
    # `output.content` is a string when content_type is "text"
    print(res.output.content[:500] + "..." if len(res.output.content) > 500 else res.output.content)

    if res.output.sources:
        print(f"\nSources ({len(res.output.sources)}):")
        for source in res.output.sources:
            print(f"  - {source.title or 'Untitled'}: {source.url}")


def research_background_request():
    """
    Research API with background mode: returns a task handle instead of the final answer.
    Poll status with `you.get_research_task(task_id)` or stream events with
    `you.stream_research_task(task_id)`.
    """
    print("\n🚀 Running Research Background Request...\n")

    assert you is not None, "SDK client not initialized"

    res = you.research(
        input="Compare the profitability of NVIDIA, AMD, and Intel over the past 5 fiscal years.",
        research_effort=ResearchEffort.DEEP,
        background=True,
    )

    assert isinstance(res, TaskResponse)
    print(f"Queued task {res.task_id} (status: {res.status.value})")
    print(f"Stream URL: {res.stream_url}")

    # Optional: poll until completion
    print("\nPolling for completion...")
    while True:
        status_res = you.get_research_task(task_id=res.task_id)
        status = status_res.status.value
        print(f"  status: {status}")
        if status in ("completed", "failed", "cancelled"):
            break
        time.sleep(5)

    if status == "completed":
        # The Result model uses extra="allow", so model_dump() recovers
        # the full ResearchResponse payload from the task detail.
        print("\nFinal answer (preview):")
        payload = status_res.result.model_dump() if status_res.result else {}
        content = payload.get("output", {}).get("content", "")
        if isinstance(content, str):
            print(content[:500] + ("..." if len(content) > 500 else ""))


def research_and_wait_example():
    """
    Research API with the research_and_wait helper: submit in background
    mode and wait for completion in one call. Returns the final TaskDetail.
    """
    from youdotcom.research_helpers import research_and_wait
    from youdotcom.models import TaskDetail

    print("\n🚀 Running Research and Wait (Helper)...\n")

    assert you is not None, "SDK client not initialized"

    try:
        detail = research_and_wait(
            you,
            timeout_s=120.0,
            input="Compare the profitability of NVIDIA, AMD, and Intel over the past 5 fiscal years.",
            research_effort=ResearchEffort.DEEP,
        )
    except TypeError as e:
        if "TaskResponse" in str(e):
            print("  Background mode not enabled on server. Skipping.")
            return
        raise

    assert isinstance(detail, TaskDetail)
    print(f"Task completed: {detail.status.value}")
    if detail.result:
        payload = detail.result.model_dump()
        content = payload.get("output", {}).get("content", "")
        if isinstance(content, str):
            print(f"\nAnswer (preview):\n{content[:500]}...")


def research_stream_example():
    """
    Research API with streaming: submit in background mode, then stream
    real-time SSE events with the tolerant stream_research helper.

    The helper yields RawStreamEvent objects, so undocumented intermediate
    event types (e.g. research.searching, response.created) arrive with
    .event as a plain str and .data as the parsed JSON payload.

    Since 3.1.2 you.stream_research_task() also tolerates unenumerated event
    names, so it no longer raises on them either. This helper still differs in
    which frames it surfaces: stream_research_task() drops data-less frames
    (a bare `event: ping` heartbeat, or one carrying only id:/retry:) and
    requires every frame to have an id and a JSON-object data, whereas this
    one yields them and accepts a data payload that is not valid JSON.
    """
    from youdotcom.research_helpers import research_background, stream_research

    print("\n🚀 Running Research Stream (Helper)...\n")

    assert you is not None, "SDK client not initialized"

    try:
        task = research_background(
            you,
            input="Compare the profitability of NVIDIA, AMD, and Intel over the past 5 fiscal years.",
            research_effort=ResearchEffort.DEEP,
        )
    except TypeError as e:
        if "TaskResponse" in str(e):
            print("  Background mode not enabled on server. Skipping.")
            return
        raise

    print(f"Queued task {task.task_id}, streaming events...\n")

    for event in stream_research(you, task_id=task.task_id):
        print(f"  event: {event.event}  data: {str(event.data)[:120]}")
        if event.event in ("response.done", "complete", "completed"):
            print("\n  Task completed via stream.")
            break
        if event.event in ("error", "failed", "cancelled"):
            print(f"\n  Task ended with: {event.event}")
            break

    # Fetch the final result via a GET
    detail = you.get_research_task(task_id=task.task_id)
    if detail.status.value == "completed" and detail.result:
        payload = detail.result.model_dump()
        content = payload.get("output", {}).get("content", "")
        if isinstance(content, str):
            print(f"\nFinal answer (preview):\n{content[:500]}...")


def research_output_schema_request():
    """
    Research API with `output_schema` for structured JSON output.
    """
    print("\n🚀 Running Research with output_schema...\n")

    assert you is not None, "SDK client not initialized"

    res = you.research(
        input="Are \"Acme Logistics LLC\" (Delaware) and \"Acme Logistics\" (Newark, NJ) the same business?",
        research_effort=ResearchEffort.STANDARD,
        output_schema={
            "type": "object",
            "properties": {
                "same_entity": {"type": "boolean"},
                "confidence": {"type": "number"},
                "evidence": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["same_entity", "confidence", "evidence"],
            "additionalProperties": False,
        },
    )

    assert isinstance(res, ResearchResponse)
    print(f"content_type: {res.output.content_type.value}")
    # output.content is Union[str, Dict[str, Any]]. When content_type is
    # "object" it is a plain dict, so index it directly.
    structured_content = res.output.content
    print(f"structured payload: {structured_content}")


def finance_research_request():
    """
    Finance Research API endpoint for finance-focused multi-step research.
    Returns a Markdown answer with citations from financial sources (SEC filings,
    earnings releases, analyst coverage, market data) instead of the open web.
    """
    print("\n🚀 Running Finance Research Request...\n")

    assert you is not None, "SDK client not initialized"

    res = you.finance_research(
        input="What were the key drivers of NVIDIA's revenue growth in fiscal year 2025?",
        research_effort=FinanceResearchEffort.DEEP,
    )

    assert isinstance(res, FinanceResearchResponse)
    print("Finance Answer:")
    # Without output_schema, finance research returns `content` as a Markdown
    # string (content_type: "text").
    content = res.output.content
    if isinstance(content, str):
        print(content[:500] + "..." if len(content) > 500 else content)

    if res.output.sources:
        print(f"\nSources ({len(res.output.sources)}):")
        for source in res.output.sources:
            print(f"  - {source.title or 'Untitled'}: {source.url}")


def finance_research_output_schema_request():
    """
    Finance Research API with `output_schema` for structured JSON output.
    """
    print("\n🚀 Running Finance Research with output_schema...\n")

    assert you is not None, "SDK client not initialized"

    res = you.finance_research(
        input="What was NVIDIA's fiscal year 2025 revenue and what drove it?",
        research_effort=FinanceResearchEffort.DEEP,
        output_schema={
            "type": "object",
            "properties": {
                "revenue": {"type": "string"},
                "drivers": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["revenue", "drivers"],
            "additionalProperties": False,
        },
    )

    assert isinstance(res, FinanceResearchResponse)
    print(f"content_type: {res.output.content_type.value}")
    # output.content is Union[str, Dict[str, Any]]. When content_type is
    # "object" it is a plain dict, so index it directly.
    structured_content = res.output.content
    print(f"structured payload: {structured_content}")
    if res.warnings:
        print(f"warnings: {res.warnings}")


def search_request_with_boost():
    """
    Search API: use `boost_domains` to prefer certain domains in ranking
    without excluding other domains. Useful when you want sources-with-preference
    rather than a strict allow-list (`include_domains`).
    """
    print("\n🚀 Running Search Request (boost_domains)...\n")

    assert you is not None, "SDK client not initialized"

    results = you.search(
        query="latest advances in fusion energy research",
        count=5,
        boost_domains=["nature.com", "science.org", "arxiv.org"],
    )

    print("Top results:")
    if results.results and results.results.web:
        for result in results.results.web[:5]:
            print(f"  - {result.title or 'Untitled'}: {result.url}")


def search_request_with_strict_operators():
    """
    Search API: use `strict_operators=True` to enforce search operators such
    as quoted phrases and `site:` exactly. By default, when the operators
    match no pages, the search relaxes them and returns the closest matches.

    It has no effect with highlights extraction (the default), so this call
    turns extraction off.
    """
    print("\n🚀 Running Search Request (strict_operators)...\n")

    assert you is not None, "SDK client not initialized"

    results = you.search(
        query='"retrieval-augmented generation" site:arxiv.org',
        count=5,
        extraction=None,
        strict_operators=True,
    )

    print("Exact matches:")
    if results.results and results.results.web:
        for result in results.results.web[:5]:
            print(f"  - {result.title or 'Untitled'}: {result.url}")
    else:
        print("No page matches the operators exactly")


def search_request_with_knowledge():
    """
    Search API: use `knowledge="core"` to add knowledge cards backed by
    licensed data providers (encyclopedias, market-data firms, reference
    publishers). They arrive in their own `results.knowledge` section.

    The section is omitted entirely when nothing relevant is found, so
    `results.knowledge` is `None` rather than an empty list. `count` caps the
    web and news sections, not knowledge.
    """
    print("\n🚀 Running Search Request (knowledge)...\n")

    assert you is not None, "SDK client not initialized"

    results = you.search(
        query="what is the capital of France",
        knowledge="core",
    )

    print("Knowledge results:")
    if results.results and results.results.knowledge:
        for card in results.results.knowledge:
            print(f"  - [{card.type}] {card.title}")
            if card.description:
                preview = card.description[:120].replace("\n", " ")
                print(f"    {preview}...")
            if card.as_of:
                print(f"    Data as of: {card.as_of}")
            credits = ", ".join(credit.name for credit in card.attribution)
            print(f"    Credit: {credits}")
    else:
        print("No knowledge results found")


def content_request_with_max_age():
    """
    Contents API: use `max_age` to control cache freshness (in seconds).
    Pass `max_age=0` to always re-fetch, or e.g. `max_age=86400` to require
    cached content less than 24 hours old.
    """
    print("\n🚀 Running Content Request (max_age)...\n")

    assert you is not None, "SDK client not initialized"

    results = you.contents(
        urls=["https://example.com/page"],
        formats=[ContentsFormats.MARKDOWN],
        crawl_timeout=20,
        max_age=86400,  # require cache less than 24 hours old
    )

    for result in results:
        print(f"  URL: {result.url}")
        if result.markdown:
            print(f"  Markdown preview: {result.markdown[:120]}...")


def extract_request():
    """
    Extract API: one web page or PDF, by URL, as clean Markdown and/or HTML.
    Replaces the Contents API for new integrations.
    """
    print("\n🚀 Running Extract Request...\n")

    assert you is not None, "SDK client not initialized"

    # Example 1: a web page as Markdown and HTML
    print("Example 1: Extracting a web page...")
    page = you.extract(
        url="https://you.com",
        full_page={"extraction_formats": [ExtractionFormat.MARKDOWN, ExtractionFormat.HTML]},
    )
    print(f"  URL: {page.url}")
    print(f"  Title: {page.title}")
    if page.contents and page.contents.full_page:
        full_page = page.contents.full_page
        if full_page.markdown:
            print(f"  Markdown preview: {full_page.markdown[:100]}...")
        if full_page.html:
            print(f"  HTML length: {len(full_page.html)} characters")
    else:
        print("  Nothing was extracted")

    print("\n" + "-" * 40 + "\n")

    # Example 2: a PDF with lite parsing and a longer timeout
    print("Example 2: Extracting a PDF...")
    try:
        page = you.extract(
            url="https://arxiv.org/pdf/2310.06825",
            parse_effort=ParseEffort.LITE,
            timeout=60,
        )
    except errors.ExtractError as e:
        # Branch on the stable code; retryable says whether to try again
        print(f"  Extract error: {e.code} (retryable={e.retryable}, request_id={e.request_id})")
        return
    if page.contents and page.contents.full_page and page.contents.full_page.markdown:
        print(f"  Markdown preview: {page.contents.full_page.markdown[:100]}...")


# Available functions menu
FUNCTIONS = [
    {"name": "Search Request (extraction)", "fn": search_request},
    {"name": "Search Request (deprecated livecrawl)", "fn": search_request_livecrawl_legacy},
    {"name": "Search Request (boost_domains)", "fn": search_request_with_boost},
    {"name": "Search Request (strict_operators)", "fn": search_request_with_strict_operators},
    {"name": "Search Request (knowledge)", "fn": search_request_with_knowledge},
    {"name": "Extract Request", "fn": extract_request},
    {"name": "Content Request", "fn": content_request},
    {"name": "Content Request (max_age)", "fn": content_request_with_max_age},
    {"name": "Research Request", "fn": research_request},
    {"name": "Research Background Mode", "fn": research_background_request},
    {"name": "Research and Wait (Helper)", "fn": research_and_wait_example},
    {"name": "Research Stream (Helper)", "fn": research_stream_example},
    {"name": "Research with output_schema", "fn": research_output_schema_request},
    {"name": "Finance Research Request", "fn": finance_research_request},
    {"name": "Finance Research with output_schema", "fn": finance_research_output_schema_request},
]


def main():
    """
    Main interactive CLI menu
    """
    global you

    print("\n╔════════════════════════════════════════╗")
    print("║       You.com API Examples Menu        ║")
    print("╚════════════════════════════════════════╝\n")

    # Get API key from user
    api_key = getpass.getpass("🔑 Enter your You.com API key: ").strip()

    if not api_key:
        print("❌ API key is required to use the You.com API.")
        return

    # Initialize the SDK inside a context manager so transports close
    # deterministically when the menu exits.
    try:
        with You(api_key_auth=api_key, timeout_ms=60_000) as you:
            print("\n✅ API key set!\n")

            # Show menu options
            for index, item in enumerate(FUNCTIONS, start=1):
                print(f"  [{index}] {item['name']}")
            print("  [0] Exit\n")

            # Get user choice
            try:
                choice = int(input("Select an option: "))
            except ValueError:
                print("❌ Invalid input. Please enter a number.")
                return

            if choice == 0:
                print("Goodbye!")
                return

            if 1 <= choice <= len(FUNCTIONS):
                selected = FUNCTIONS[choice - 1]
                print(f"\nRunning: {selected['name']}...\n")
                try:
                    selected['fn']()
                except Exception as e:
                    print(f"\n❌ Error running {selected['name']}: {e}")
            else:
                print("❌ Invalid selection. Please try again.")
    except Exception as e:
        print(f"❌ Error initializing SDK: {e}")
        return


if __name__ == "__main__":
    main()
