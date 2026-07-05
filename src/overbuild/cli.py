import asyncio
import json

import click

from overbuild.models import SearchResult, SearchSource
from overbuild.search.aggregator import search_registries

_PM_INSTALL = {"pypi": "pip install {}", "npm": "npm install {}", "cargo": "cargo add {}"}


def _install_hint(r: SearchResult) -> str | None:
    template = _PM_INSTALL.get((r.package_manager or "").lower())
    if template and r.source == SearchSource.ECOSYSTEMS:
        return template.format(r.name)
    return None


def _row(r: SearchResult) -> dict[str, object]:
    return {
        "name": r.name,
        "description": r.description,
        "url": r.url,
        "source": r.source.value,
        "install": _install_hint(r),
        "stars": r.stars,
        "downloads_monthly": r.downloads_monthly,
        "last_updated": r.last_updated,
        "relevance": r.relevance_score,
    }


@click.command()
@click.argument("query")
@click.option("--lang", "-l", default=None, help="Target language/ecosystem (e.g. python)")
@click.option("--limit", "-n", default=8, help="Max candidates to return")
def main(query: str, lang: str | None, limit: int) -> None:
    """Search live package registries for existing solutions. Prints JSON to stdout.

    Meant to be called by an agent AFTER it has checked the local codebase and
    installed dependencies and found nothing that fits.
    """
    results = asyncio.run(search_registries(query, lang))
    click.echo(json.dumps([_row(r) for r in results[:limit]], indent=2))


if __name__ == "__main__":
    main()
