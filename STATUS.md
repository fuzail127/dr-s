# STATUS: Dr S

> **What this file is:** the one place to find where the project stands, so neither people nor AI assistants have to read the code to find out. The *what and why* are in [README.md](README.md). Keep this file short and true.

| | |
|---|---|
| **Last updated** | 2026-12-06, by the engineering lead (with an AI assistant) |
| **Phase** | **0: Requirements and setup.** There is no application code yet. |
| **Deadline** | **Unknown: fill in** the date, time and timezone of the competition submission (O-1) |
| **Demo readiness** | 0 of 5 scenarios working (README §7) |
| **Repo** | Private GitHub repo `fuzail127/dr-s`. Branch `main`. |

## 1. At a glance

| Area | State | Notes |
|---|---|---|
| Requirements (README v0.1) | **Drafted** | Waiting on the clinical lead's review of §3–§7 |
| GitHub repo | **Done** | Private. Clinical lead's invite **pending**: we need their GitHub username (O-6) |
| Knowledge graph (graphify) | **Done for the docs** | `graphify-out/`. Rebuild after changes (§7 below) |
| Synthetic data (Synthea) | Not started | |
| Demo scenarios (S1–S5) | Drafted in README §7 | The clinical lead rewrites them; no files yet |
| Clinical rules (`rules/`) | Not started | Every threshold is a placeholder until signed off |
| MCP server (`mcp_server/`) | Not started | Blocked on O-2 (stack) |
| Patient chat UI | Not started | |
| Physician inbox UI | Not started | |
| Eval set (`evals/`) | Not started | Must be written *before* tuning (README §6) |
| Pitch and backup video | Not started | |

**Clinical sign-off tracker** (nothing goes into the demo as "signed off" until it's ticked here):

| Item | Signed off by the clinical lead? |
|---|---|
| Red-flag list and the Arabic emergency wording | no |
| Drug list for the demo | no |
| Monitoring thresholds and the source for each rule | no |
| Interaction table | no |
| Demo scenarios S1–S5 | no |

## 2. What exists (file map)

| Path | What it is |
|---|---|
| `README.md` | Requirements, context, architecture, data plan, demo scenarios, glossary |
| `STATUS.md` | This file |
| `.gitignore` | Ignores secrets, generated data, and graphify's cache and machine-specific files |
| `graphify-out/` | Knowledge graph of the repo: `GRAPH_REPORT.md` (read this), `graph.json`, `graph.html` |

## 3. Decisions

Status values: **agreed** (both leads OK'd it) · **proposed** (waiting on the other lead) · **superseded**.

| ID | Decision | Status | Why |
|---|---|---|---|
| D-1 | The AI recommends and the physician decides. No autonomous clinical actions. | agreed | The clinical lead's spec; the evidence; Trusted AI scoring; regulation |
| D-2 | Build a thin but working product (chat + inbox + tool server), not just a dataset and a model | proposed | A live demo needs screens, and the clinical lead's own reading said a usable product is needed to show it works |
| D-3 | MCP-first: the logic lives in an MCP server with a thin single-model agent; no multi-agent setup | proposed | Testable safety logic; Claude Desktop as a fallback demo; one set of tools for both screens (README §5) |
| D-4 | Synthetic data only: Synthea plus hand-authored scenarios | agreed | Privacy and PDPL; no access to real data in time anyway |
| D-5 | Red flags are rule-based first. The language model can only add an escalation, never remove one. | proposed | Safety-critical logic shouldn't depend on prompt wording |
| D-6 | Readmissions is the impact story, not a feature in this build | proposed | A prediction model is a separate product and wouldn't fit the time we have |
| D-7 | No real Epic integration: a mock inbox, FHIR R4 data, and no copying of Epic's UI or logo | proposed | Not feasible in days; FHIR keeps the SMART on FHIR path credible; avoids trademark problems |
| D-8 | Text in Arabic and English first; voice is a stretch goal | proposed | Gulf-dialect speech recognition is a risk; text carries the same demo value |
| D-9 | Clinical rules live in files the clinical lead can edit, each with an ID and a source | proposed | The clinician owns the medicine; the rationale can cite the source |
| D-10 | Name the repo and folder `dr-s` (no space) | done | GitHub doesn't allow spaces; matching clones; avoids path-quoting bugs |

## 4. Open questions and blockers

| ID | Question | Owner | Blocks |
|---|---|---|---|
| O-1 | Competition: its name, the **deadline** (date, time, timezone), the rubric, and the demo format and length (live? video? minutes?) | both | scoping everything |
| O-2 | **Stack and language-model provider.** Recommendation: whatever the engineering lead is fastest in. If there's no preference, use one language end to end. The model must handle Arabic well. | engineering lead | all code |
| O-3 | Which 4–5 drugs the demo covers (proposed: an ACE inhibitor, metformin, a statin, warfarin, insulin) | clinical lead | data, rules |
| O-4 | Final thresholds and sources for each drug; the final red-flag list; the Arabic emergency wording; whether to show 997, 911 or both | clinical lead | rules, S3 |
| O-5 | Full citation for "Ong 2025" (the co-pilot evidence) and any other evidence for the pitch | clinical lead | pitch |
| O-6 | The clinical lead's **GitHub username**, so we can send the collaborator invite (their email isn't public on GitHub) | engineering lead | clinical lead's access |
| O-7 | Language of the physician packet: English only, or both languages? | clinical lead | inbox UI |
| O-8 | Where the pill images come from (curated and licensed, or generic icons) | both | FR-1.1 |

## 5. Next steps (in order)

1. **Clinical lead:** review README §3–§7, answer O-3, O-4 and O-7, and confirm or reject D-2, D-3 and D-5 to D-9.
2. **Both:** settle O-1 (the deadline drives the cuts) and O-2.
3. Generate a Synthea population with a fixed seed. Check that the target drugs and labs appear (README §6).
4. Write the `rules/` files (red flags, monitoring rules, interactions, question bank). The clinical lead supplies the content.
5. **Clinical lead:** write the eval set (30–50 messages with the expected route and red-flag result) *before* any tuning.
6. Build the MCP server tools with tests, then connect it to Claude Desktop and run S1–S5 there. This is the fallback demo.
7. Build the patient chat (Arabic and English), the physician inbox and the reply loop.
8. Hand-author the S1–S5 scenario patients and run the eval set.
9. Rehearse, record the backup video and finish the pitch.

## 6. Risks

| ID | Risk | Mitigation |
|---|---|---|
| R-1 | Only a few days and two people | P0 only; the Claude Desktop fallback (step 6); the backup video |
| R-2 | Synthea is US-centric | Localise what's displayed; hand-author the scenario patients |
| R-3 | Safety claims without evidence | A separate eval set written before tuning; scenarios labelled as demos |
| R-4 | No free drug-interaction or pill-image API | A curated interaction table and images or icons |
| R-5 | Arabic quality (dialect; voice) | Text first; the clinical lead reviews every Arabic string |
| R-6 | The live demo fails (network or API) | The backup video; nothing needs the internet except the model API |
| R-7 | Physicians rubber-stamp AI recommendations (automation bias) | Friction matches risk (FR-2.5) |

## 7. How to update this file (people and AI assistants)

- **With every meaningful change** (a feature works, a decision is made, a blocker is found or cleared):
  - update **Last updated**, the **At a glance** table and the **file map**;
  - add a line to the **Changelog**.
- **Write facts, not hopes.** "Works", "partly works (what's missing)" or "not started". If you haven't tested it, say "untested".
- **When a decision changes,** edit its row, add the date, and set the old one to *superseded*. Don't delete history.
- **Keep it under about 200 lines.** Fold old changelog entries into one line per day.
- **After changing files, refresh the knowledge graph.** In Claude Code, run `/graphify . --update`. Then commit `graphify-out/` (the cache is ignored).

## 8. Changelog

- **2026-12-06**: Repo created (private). README v0.1 (requirements) and STATUS written. graphify graph built over the docs. Invite to the clinical lead pending their GitHub username.
