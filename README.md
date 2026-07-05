# OverBuild Detector

**Before you build, check if it already exists.**

A lightweight precheck for AI coding agents (Claude Code, Cursor). When you ask the
agent to build something, it first checks whether the capability already lives in
your **codebase**, your **installed dependencies**, the **standard library**, or a
**well-known package** — and recommends reuse over rebuild.

Two pieces, nothing else:

- **A skill / rule** — the procedure the agent follows before writing code.
- **`overbuild-search`** — a tiny CLI that searches live package registries
  (ecosyste.ms + GitHub) and prints JSON candidates. No LLM, no server, no API key.

The agent does the reasoning. The CLI only does the one thing the agent can't:
look up packages that exist in the world right now.

## Install

```bash
uv tool install .          # or: pipx install .
overbuild-search "retry with backoff" --lang python
```

`overbuild-search` needs no configuration. Set `OVERBUILD_GITHUB_TOKEN` to raise the
GitHub rate limit (optional).

## Wire it into your agent

**Claude Code** — copy the skill into your skills dir:

```bash
cp -r skill/overbuild-check ~/.claude/skills/
```

**Cursor** — the repo ships `.cursor/rules/overbuild-check.mdc`; Cursor picks it up
automatically for this project. Copy it into other projects as needed.

Both point at the same `overbuild-search` CLI, so any agent with shell access works —
no MCP wiring, no running server.

## The procedure

Before writing new code for a general capability, the agent climbs this ladder and
stops at the first rung that fits:

1. **Already in this codebase?** Grep for it → reuse it.
2. **Already an installed/declared dependency?** Read `pyproject.toml` /
   `requirements.txt`, `pip list` → use it.
3. **Standard library covers it?** → use it, no dependency.
4. **A known package?** `overbuild-search "<capability>" --lang python` → recommend
   the best maintained hit + its install command.
5. **Nothing fits?** Build the *smallest* version, not a framework.

Bespoke domain logic is exempt — this is for the generic stuff people reinvent.

## `overbuild-search`

```bash
overbuild-search "rate limiter for fastapi" --lang python --limit 5
```

```json
[
  {
    "name": "laurentS/slowapi",
    "description": "A rate limiter for Starlette and FastAPI",
    "url": "https://github.com/laurentS/slowapi",
    "source": "github",
    "install": null,
    "stars": 2027,
    "relevance": 0.778
  }
]
```

`--lang` maps to an ecosystem (python→pypi, javascript→npm, rust→cargo, …). Adding a
new registry source is one module in `src/overbuild/search/` + one line in the
aggregator.

## Why not Codacy / Qodo?

Those fire at PR-review time, as a SaaS, without seeing your codebase before code is
written. This fires **before** code is written, checks **your** repo and deps first,
runs **locally**, and needs no account.

## Development

```bash
uv sync --extra dev
uv run pytest -q
uv run ruff check src tests
uv run mypy src
```

## License

Apache License 2.0 — free to use and build on, with attribution required.
See [LICENSE](LICENSE) and [NOTICE](NOTICE).

Original concept and architecture by **Akshay Dhotre** ([@akshayDhotre](https://github.com/akshayDhotre)).
