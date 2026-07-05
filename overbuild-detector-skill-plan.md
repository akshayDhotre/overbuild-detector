# OverBuild Detector — Lightweight Skill Revamp

Revised plan (supersedes the earlier "keep the server + add dashboard" plan, which
grew the codebase instead of shrinking it). Decisions below came out of a grilling
session; the strip-in-place implementation is done on branch `lightweight-skill`.

## The insight

The heavy parts of the old repo (two LLM calls, FastAPI, MCP server, observability,
Terraform, Docker) are exactly the parts an **agent skill doesn't need** — the agent
*is* the LLM and already has Grep/Read/Bash. The only capability the agent genuinely
lacks is looking up packages that exist in the world right now. So: keep the registry
search, delete everything else, and let the agent do the reasoning.

Result: **~2,585 LOC → ~400 LOC.**

## Resolved decisions

| Question | Decision |
|---|---|
| Core job vs ponytail | Keep the live **registry search** — the thing the model can't know from memory. |
| Engine shape | **Dumb data tool**: returns raw candidates, no internal LLM. Agent parses + synthesizes. |
| Transport | **Plain CLI via Bash** (`overbuild-search`), not MCP. Zero per-client wiring, portable. |
| Local checks | **Agent does them natively** (Grep + Read manifest + `pip list`); CLI is network-only. |
| Trigger | **Standalone description-triggered skill**, composes with ponytail but doesn't require it. |
| v1 sources | **ecosyste.ms + GitHub** (both keyless; GitHub token optional). Extensible per-source. |
| Execution | **Strip this repo in place** on a branch. |
| Clients | **Claude Code (SKILL.md) + Cursor (.mdc rule)**. |

## What shipped

- `src/overbuild/cli.py` — `overbuild-search "<capability>" --lang python` → JSON.
- `src/overbuild/search/` — `ecosystems.py`, `github_search.py`, `aggregator.py`
  (`search_registries` entry point), `cache.py`. No LLM.
- `src/overbuild/models.py` — slim `SearchResult` / `SearchSource`.
- `src/overbuild/config.py` — optional `OVERBUILD_GITHUB_TOKEN`, cache TTL. No pydantic-settings.
- `skill/overbuild-check/SKILL.md` — the precheck procedure (Claude Code).
- `.cursor/rules/overbuild-check.mdc` — same procedure (Cursor).
- Tests: `tests/test_search/*`, `tests/test_cli.py`. All pass; ruff + mypy clean.

## Deleted

`core/` (parser, synthesizer, scorer, pipeline, llm), `mcp/`, `api/` (FastAPI + UI),
`observability/`, `infra/`, `Dockerfile`, `docker-compose.yml`, `main.py`, `eval/`,
`scripts/`, the librariesio/npm/stackoverflow searchers, and their tests. Dependencies
dropped: anthropic, fastapi, uvicorn, mcp, structlog, pydantic-settings.

## Known risks / follow-ups

- **Description-triggering can miss** — if the agent doesn't self-invoke, tighten the
  SKILL.md description. Cursor rule uses `alwaysApply` to compensate.
- **ecosyste.ms is the single online dependency** for package data; GitHub is the
  fallback signal. Its `lookup` API now requires a `purl` (already handled).
- **Fixed the pre-existing ecosyste.ms breakage**: the old code queried `name`+`ecosystem`,
  which the API no longer accepts.

## Later (YAGNI until asked)

- More registry sources (npm/cargo/etc.) — add a module + one aggregator line per source.
- Copilot / other clients — same CLI, just another trigger doc.
- Human-readable CLI output — JSON-only for now; the agent consumes it.
