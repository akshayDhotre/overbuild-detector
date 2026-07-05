import pytest

from overbuild.models import SearchResult, SearchSource
from overbuild.search.aggregator import _sanitize_error, deduplicate_and_rank, search_all_sources


def test_deduplicate_and_rank() -> None:
    results = [
        SearchResult(
            source=SearchSource.GITHUB,
            name="slowapi",
            description="FastAPI rate limiter package",
            url="https://github.com/laurentS/slowapi",
            stars=3200,
            is_maintained=True,
            language="python",
        ),
        SearchResult(
            source=SearchSource.GITHUB,
            name="slowapi",
            description="duplicate",
            url="https://github.com/laurentS/slowapi/",
            stars=3000,
            is_maintained=True,
            language="python",
        ),
    ]
    ranked = deduplicate_and_rank(results, keywords=["rate", "limit", "fastapi"], language="python")
    assert len(ranked) == 1
    assert ranked[0].relevance_score > 0.5


def test_sanitize_error_redacts_secrets() -> None:
    raw = (
        "403 for url https://example.test/search?api_key=abc123&key=xyz789&token=t0k3n "
        "Authorization: Bearer supersecret"
    )
    sanitized = _sanitize_error(raw)
    assert "abc123" not in sanitized
    assert "xyz789" not in sanitized
    assert "t0k3n" not in sanitized
    assert "supersecret" not in sanitized
    assert "***REDACTED***" in sanitized


@pytest.mark.asyncio
async def test_search_all_sources_tolerates_failures(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    async def fake_ok(query: str, language: str | None = None):  # type: ignore[no-untyped-def]
        _ = query, language
        return [
            SearchResult(
                source=SearchSource.ECOSYSTEMS,
                name="slowapi",
                description="FastAPI rate limiter",
                url="https://pypi.org/project/slowapi",
                stars=1000,
            )
        ]

    async def fake_fail(query: str, language: str | None = None):  # type: ignore[no-untyped-def]
        _ = query, language
        raise RuntimeError("provider failed")

    monkeypatch.setattr("overbuild.search.aggregator.search_ecosystems", fake_ok)
    monkeypatch.setattr("overbuild.search.aggregator.search_github", fake_fail)

    results, sources = await search_all_sources("fastapi rate limiter", "python")
    assert len(results) == 1
    assert SearchSource.GITHUB not in sources
    assert SearchSource.ECOSYSTEMS in sources
