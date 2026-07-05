from enum import StrEnum

from pydantic import BaseModel, Field


class SearchSource(StrEnum):
    GITHUB = "github"
    ECOSYSTEMS = "ecosystems"
    # ponytail: add a member here when you add a searcher module + register it in aggregator.


class SearchResult(BaseModel):
    """Normalized package/repo hit across providers."""

    source: SearchSource
    name: str
    description: str
    url: str
    relevance_score: float = Field(default=0.0, ge=0.0, le=1.0)

    stars: int | None = None
    downloads_monthly: int | None = None
    dependents_count: int | None = None

    last_updated: str | None = None
    is_maintained: bool | None = None
    license: str | None = None

    language: str | None = None
    package_manager: str | None = None
