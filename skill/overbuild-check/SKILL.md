---
name: overbuild-check
description: >
  Precheck before building. Use BEFORE writing a new helper/util/module, before
  adding a dependency (pip install / adding to pyproject/requirements), or before
  implementing anything that "feels like it might already exist". Checks the local
  codebase and installed packages first, then live package registries, and recommends
  reuse over rebuild.
---

# Overbuild check

Your job: stop the user from rebuilding something that already exists. Run this the
moment a request implies writing new code for a general capability (rate limiting,
retries, caching, file watching, parsing, HTTP, dates, CLI args, JSON logging, etc.).

Do NOT run it for genuinely bespoke domain logic (their business rules, their schema).

## Procedure

Climb this ladder and stop at the first rung that answers the request.

1. **Already in this codebase?** Grep for the capability by name and by concept
   (`Grep` for likely function/class names, related keywords). If a helper, util,
   or module already does it → reuse that. This is the strongest possible result.

2. **Already an installed/declared dependency?** Read `pyproject.toml` /
   `requirements.txt` and, if a venv is active, run `pip list` (or `uv pip list`).
   If a dependency already pulled into the project solves it → use it. No install
   needed, no new dependency.

3. **Standard library?** If Python stdlib covers it (`functools.lru_cache`,
   `itertools`, `pathlib`, `sqlite3`, `datetime`, `argparse`…), use it. No dependency.

4. **A well-known package on a registry?** Only now, and only if 1–3 found nothing,
   search live registries:

   ```
   overbuild-search "<the capability in a few words>" --lang python
   ```

   It prints JSON candidates (name, description, url, install, stars, relevance).
   Pick the best-fit maintained one and recommend it with its install command.

5. **Genuinely nothing fits?** Then building is justified. Recommend the *smallest*
   implementation — ideally a one-liner or a few lines — not a framework.

## Output to the user

Report what you found and your recommendation, briefly:

- **Reuse (codebase/dep/stdlib):** name it, show how to call it, don't write new code.
- **Install existing:** name the package + install command + a one-line usage sketch.
- **Build:** state that nothing fit and why, then propose the minimal version.

Keep it short. The point is to save the user from overbuilding, not to lecture.

## Notes

- `overbuild-search` needs no API key. A `OVERBUILD_GITHUB_TOKEN` env var raises the
  GitHub rate limit but is optional.
- Language other than Python: pass `--lang <lang>` (e.g. `--lang javascript`). Local
  checks (rungs 1–3) are the same idea — read that ecosystem's manifest.
