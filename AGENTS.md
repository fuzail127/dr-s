# Agent guide: dr-s

Read this first. It's short on purpose, so it's cheap to load every session.

## Read order

1. **`STATUS.md`**: where the project stands. This is the source of truth.
2. **`README.md`**: what we're building and why. Read only the section you need.
3. **Code**, last.

Don't crawl the whole repo. For questions like "where is X" or "what uses Y", check `graphify-out/GRAPH_REPORT.md`, or run `graphify query "<question>"`, before you grep.

## Layout

```
rules/            clinical content as YAML. Change data, not code. The clinical lead owns it;
                  rules marked signed_off: false are placeholders.
sources/          reference-data snapshots (RxNorm, SFDA brands, openFDA/DailyMed labels). Committed;
                  built only by `drs refdata`. The engine reads them offline (STATUS D-25).
scenarios/        demo patients S1–S5: patient + scripted request + expected outcome (tests read these)
src/drs/          pure engine: red_flags, checks, reconcile, routing, recommend
                  → packet → pipeline → mcp_server, cli and web/ (FastAPI + Jinja templates,
                  static/app.css; design rules in STATUS D-23)
tests/safety/     must pass 100%: red flags, interactions, missing data. Run first.
tests/workflow/   scenario end-to-end tests and the physician decision flow
evals/            clinical lead's message set (scored with `drs eval`)
docs/             pitch and IP notes
var/  data/       runtime state and generated data. Gitignored: never read them.
```

## Commands

```
uv sync                        # install
uv run pytest tests/safety -x  # safety gate (100%)
uv run pytest                  # everything
uv run drs demo all            # run S1–S5 end to end in the terminal
uv run drs eval evals/messages.yaml
uv run drs-mcp                 # MCP server (stdio), for Claude Desktop and other clients
uv run drs-web                 # web UI at http://localhost:8000 (shares var/state.json with drs-mcp)
uv run drs import <dir>        # Synthea FHIR R4 bundles -> data/patients/ (synthetic only)
uv run drs try <patient> [med] # list a patient's medicines, or send a request and print the packet
uv run drs refdata fetch       # RxNorm + openFDA/DailyMed labels -> sources/ (needs network)
uv run drs refdata sfda [file] # Saudi brands from the SFDA Drugs List page (or a .xlsx/.csv) -> sources/
uv run drs refdata show [drug] # what the snapshots hold
```

## Rules

- **Safety logic is deterministic code plus YAML.** A language model never decides that something is *not* a red flag, never picks a dose, and never invents lab values.
- **Missing data fails closed:** flag it, never pass it silently. Engine errors are loud; don't swallow them.
- **No clinical values hard-coded in Python.** A new rule goes into `rules/*.yaml` with an `id`, a `source` and `signed_off: false`.
- **Synthetic data only.** No real patient data anywhere.
- Keep modules under about 200 lines, with one job each.
- **After a meaningful change:**
  - update `STATUS.md`;
  - run the tests;
  - refresh the graph (`/graphify . --update`).
- Commit messages and pull requests get **no AI co-author or attribution lines**.
