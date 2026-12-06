# STATUS: Dr S

> **What this file is:** the one place to find where the project stands, so neither people nor AI assistants have to read the code to find out. The *what and why* are in [README.md](README.md); the folder map and commands are in [AGENTS.md](AGENTS.md). Keep this file short and true.

| | |
|---|---|
| **Last updated** | 2026-12-06, by the engineering lead (with an AI assistant) |
| **Phase** | **1: Working skeleton.** The engine, the MCP server and the terminal demo work end to end. There is no web UI yet. |
| **Deadline** | **Unknown: fill in** the date, time and timezone of the competition submission (O-1) |
| **Demo readiness** | 5 of 5 scenarios run end to end in the terminal (`uv run drs demo all`) and through MCP. Not yet in a UI. |
| **Tests** | 71 passing (`uv run pytest`). The safety gate is 49 of 49 (`uv run pytest tests/safety -x`). |
| **Repo** | Private GitHub repo `fuzail127/dr-s`, branch `main` |

## 1. At a glance

| Area | State | Notes |
|---|---|---|
| Requirements (README v0.1) | Drafted | Waiting on the clinical lead's review |
| Folder structure and agent guide | **Done** | `AGENTS.md` (`CLAUDE.md` imports it) keeps each session's token cost low |
| Clinical rules (`rules/*.yaml`) | **Drafted; none signed off** | Red flags, monitoring, interactions, side effects, labs, bilingual messages |
| Demo scenarios S1–S5 (`scenarios/`) | **Done (draft)** | Each holds a synthetic patient, the scripted request and the expected outcome. The tests read them. |
| Engine (`src/drs/`) | **Works** | Pure functions for red flags, checks, reconciliation, routing and the recommendation; then the packet, then the pipeline |
| Physician decision and patient reply | **Works** | Critical packets need an acknowledgement; modify and reject need a note; everything is audited; the reply comes in the patient's language |
| MCP server (`drs-mcp`) | **Works** | 9 tools, checked over stdio with a real MCP client. Validation errors reach the model with their reason. |
| Terminal demo (`drs demo`) | **Works** | Prints the patient's view, the packet, the decision and the reply |
| Eval scorer (`drs eval`) | **Works** | `evals/messages.template.yaml` holds 4 examples. The real set is waiting on the clinical lead. |
| Patient chat UI / physician inbox UI | Not started | Next. A thin UI, appearance later (as requested) |
| Free-text understanding by a language model | Not started | For now the MCP client (Claude) does the conversation |
| Synthea import | Not started | Synthea needs Java 17+, which isn't installed (O-11) |
| Pitch | **Drafted** | `docs/pitch.md` |
| IP notes | **Drafted** | `docs/ip-notes.md` (not legal advice) |
| Backup video | Not started | |

**Clinical sign-off tracker** (nothing goes into the demo as "signed off" until it's ticked here):

| Item | File | Signed off by the clinical lead? |
|---|---|---|
| Red-flag list, terms (English and Arabic) and the emergency wording | `rules/red_flags.yaml`, `rules/messages.yaml` | no |
| Drug list and Arabic names | `rules/drugs.yaml` | no |
| Monitoring thresholds and the source for each rule | `rules/monitoring.yaml` | no |
| Interaction and duplication table | `rules/interactions.yaml` | no |
| Side-effect rules | `rules/side_effects.yaml` | no |
| Demo scenarios S1–S5 | `scenarios/` | no |

## 2. What exists (file map)

| Path | What it is |
|---|---|
| `README.md` / `STATUS.md` / `AGENTS.md` (+ `CLAUDE.md`) | What and why / where we are / how to work in the repo |
| `rules/` | Clinical content as YAML. Each rule has an `id`, a `source` and `signed_off` |
| `scenarios/S1…S5_*.yaml` | Demo patients, their requests and the expected outcomes |
| `src/drs/models.py, text.py, rules.py, data.py` | Types; English and Arabic normalisation; rule loading and validation; scenario loading |
| `src/drs/red_flags.py, checks.py, reconcile.py, routing.py, recommend.py` | The deterministic engine |
| `src/drs/packet.py, store.py, pipeline.py` | The packet and its text rendering; JSON state and audit log in `var/`; the end-to-end flow |
| `src/drs/mcp_server.py, cli.py` | The MCP server (`drs-mcp`) and the terminal tool (`drs`) |
| `tests/safety/` | The 100% gate: red flags (English and Arabic), interactions in both directions, missing data |
| `tests/workflow/`, `tests/test_rules_integrity.py` | Scenarios, the decision flow, the MCP tools, rule-file consistency |
| `evals/messages.template.yaml` | The format for the clinical lead's eval set |
| `docs/pitch.md`, `docs/ip-notes.md` | The hospital pitch, and the patent and IP research |
| `graphify-out/` | Knowledge graph (`GRAPH_REPORT.md`) |

## 3. Decisions

Status values: **agreed** (both leads OK'd it) · **proposed** (waiting on the other lead) · **superseded**.

| ID | Decision | Status | Why |
|---|---|---|---|
| D-1 | The AI recommends and the physician decides. No autonomous clinical actions. | agreed | The clinical lead's spec; the evidence; Trusted AI scoring; regulation |
| D-2 | Build a thin but working product, not just a dataset and a model | proposed (built) | A live demo needs screens; a usable product shows it works |
| D-3 | MCP-first: the logic lives in an MCP server with a thin single-model agent | proposed (built) | Testable safety logic; Claude Desktop as a fallback demo; one set of tools for every screen |
| D-4 | Synthetic data only | agreed | Privacy and PDPL. The loader refuses scenarios not marked `synthetic: true` |
| D-5 | Red flags are rule-based first. The language model can only add an escalation. | proposed (built) | Safety logic shouldn't depend on prompt wording |
| D-6 | Readmissions is the impact story, not a feature | proposed | Separate product; no time |
| D-7 | No real Epic integration: a mock inbox, FHIR R4, no copying of Epic's UI | proposed | Not feasible in days; avoids trademark problems |
| D-8 | Text in Arabic and English first; voice is a stretch goal | proposed | Dialect speech recognition is a risk |
| D-9 | Clinical rules live in YAML the clinical lead can edit, each with an id, a source and a sign-off flag | proposed (built) | The clinician owns the medicine; the rationale cites the source |
| D-10 | Repo and folder named `dr-s` | done | No spaces; matching clones |
| D-11 | Stack: Python 3.12+, uv, MCP Python SDK **v2** (`MCPServer`, pinned `<3`), pytest, YAML | done, 2026-12-06 | Fastest for rules, data and tests. Settles the stack half of O-2 |
| D-12 | The angioedema red flag applies to **any** drug, not only ACE inhibitors | proposed | Swelling after any drug can be an allergic emergency, and missing it is worse than an extra alert. The clinical lead confirms |
| D-13 | Keyword screens over-trigger on purpose: "no chest pain" still escalates | proposed | A safe failure. The language model may add context for the care team but can't cancel the escalation |
| D-14 | Approving a packet with a **critical** check needs a written acknowledgement; modify and reject need a note | done | Guards against rubber-stamping (FR-2.5); the patient always gets a reason |
| D-15 | The ECC plugin is installed only for this repo (local scope) with its hooks **off** | done | Avoids token overhead and clashes with superpowers; easy to change later |

## 4. Open questions and blockers

| ID | Question | Owner | Blocks |
|---|---|---|---|
| O-1 | Competition: name, **deadline** (date, time, timezone), rubric, demo format and length | both | scoping |
| O-2 | ~~Stack~~ (D-11). Still open: will the web UI call a language model API directly (and which one), or rely on MCP clients only? | engineering lead | free-text understanding in the UI |
| O-3 | Which drugs the demo covers (currently: ACE inhibitor, CCB, metformin, statin, warfarin, insulin and sulfonylurea, plus ibuprofen as OTC) | clinical lead | rules |
| O-4 | Thresholds and sources; the final red-flag list and its Arabic terms; the emergency wording; whether to show 997, 911 or both; a mental-health line for the crisis message | clinical lead | sign-off |
| O-5 | Full citation for "Ong 2025", and published figures for the pitch | clinical lead | pitch |
| O-6 | The clinical lead's **GitHub username**, so we can send the invite (their email isn't public on GitHub) | engineering lead | their access |
| O-7 | Physician packet language: English only, or both? | clinical lead | inbox UI |
| O-8 | Pill images (licensed) or generic icons? | both | FR-1.1 UI |
| O-9 | **IP:** a founders' agreement; reading the competition's IP terms; deciding whether to seek a priority filing *before* the demo (docs/ip-notes.md) | both | the public demo |
| O-10 | Arabic review of `rules/messages.yaml` and the Arabic red-flag terms | clinical lead | the demo |
| O-11 | Synthea: install Java 17+ and download the Synthea jar, or use pre-generated sample data? Neither is done. | engineering lead | Synthea import |

## 5. Next steps (in order)

1. **Clinical lead:**
   - review `rules/*.yaml` and `scenarios/`;
   - answer O-3, O-4, O-7 and O-10;
   - write `evals/messages.yaml` (30–50 messages) **before** anyone tunes the rules;
   - run `uv run drs eval evals/messages.yaml`.
2. **Both:** settle O-1 and O-9 (the deadline drives the cuts; IP has to be settled before any public demo).
3. Build a thin web UI on top of `pipeline.py`: a patient chat (pick a medication, then the request type, the questions and free text) and the physician inbox (urgent alerts, then packets, then the decision). Function first, looks later.
4. Optionally, a language-model layer: turn free text into structured answers and polish the 2-line summary. It must never change routing or red flags (D-5).
5. Synthea importer (O-11) using `rules/labs.yaml` LOINC codes, with unit conversion.
6. Time S2 by hand vs. with the packet for the pitch (docs/pitch.md). Rehearse. Record the backup video.

## 6. Risks

| ID | Risk | Mitigation |
|---|---|---|
| R-1 | Only a few days and two people | P0 only; Claude Desktop as a fallback demo (it works now); the backup video |
| R-2 | Synthea is US-centric | Localise what's displayed; hand-authored scenarios (done) |
| R-3 | Safety claims without evidence | A separate eval set written before tuning (`drs eval`); scenarios labelled as demos |
| R-4 | No free drug-interaction or pill-image API | A curated table; the packet says it isn't a complete database |
| R-5 | Arabic quality | Normalisation plus clinician-reviewed terms (O-10); text first |
| R-6 | The live demo fails | The terminal and Claude Desktop paths need no UI; the backup video |
| R-7 | Physicians rubber-stamp AI recommendations | One-click approval only when every check is clean; critical checks need an acknowledgement (D-14) |
| R-8 | Keyword red flags miss phrasings nobody has seen yet | The eval set; the language model can only add escalations; the clinical lead extends the terms |
| R-9 | The MCP SDK API changes (v1 to v2 already renamed `FastMCP`) | Pinned `mcp>=2.3,<3`; `tests/workflow/test_mcp_tools.py` |
| R-10 | IP or ownership dispute between founders, or a competition taking rights to the work | O-9: a founders' agreement and reading the terms *before* the demo |

## 7. How to update this file (people and AI assistants)

- **With every meaningful change** (a feature works, a decision is made, a blocker is found or cleared):
  - update **Last updated**, **Tests**, the **At a glance** table and the **file map**;
  - add a line to the **Changelog**.
- **Write facts, not hopes.** "Works", "partly works (what's missing)" or "not started". If you haven't tested it, say "untested".
- **When a decision changes,** edit its row, add the date, and set the old one to *superseded*. Don't delete history.
- **Keep it under about 200 lines.** Fold old changelog entries into one line per day.
- **After changing files:**
  - run `uv run pytest`;
  - refresh the graph (`/graphify . --update` in Claude Code);
  - commit `graphify-out/` (the cache is ignored).

## 8. Changelog

- **2026-12-06 (2)**:
  - Skeleton built: rules YAML, scenarios S1–S5, the deterministic engine, the packet, the pipeline, the MCP server (9 tools), the terminal demo, the eval scorer, and 71 tests with the safety gate at 49 of 49.
  - Added `AGENTS.md` / `CLAUDE.md`.
  - ECC installed (local scope, hooks off). Its healthcare skills shaped the design: a pure-function engine, fail-closed checks, two-way interactions, critical acknowledgements.
  - Added `docs/pitch.md` and `docs/ip-notes.md`.
- **2026-12-06 (1)**:
  - Repo created (private).
  - README v0.1 and STATUS written.
  - graphify graph built over the docs.
  - Invite to the clinical lead pending their GitHub username.
