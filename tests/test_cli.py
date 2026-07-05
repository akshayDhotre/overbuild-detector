import json

from click.testing import CliRunner

from overbuild.cli import main
from overbuild.models import SearchResult, SearchSource


def test_cli_emits_json_with_install_hint(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    async def fake_search(query: str, language: str | None = None):  # type: ignore[no-untyped-def]
        _ = query, language
        return [
            SearchResult(
                source=SearchSource.ECOSYSTEMS,
                name="slowapi",
                description="Rate limiting for FastAPI",
                url="https://pypi.org/project/slowapi",
                relevance_score=0.9,
                package_manager="pypi",
            )
        ]

    monkeypatch.setattr("overbuild.cli.search_registries", fake_search)
    result = CliRunner().invoke(main, ["rate limiter", "--lang", "python"])
    assert result.exit_code == 0
    rows = json.loads(result.output)
    assert rows[0]["name"] == "slowapi"
    assert rows[0]["install"] == "pip install slowapi"
    assert rows[0]["source"] == "ecosystems"
