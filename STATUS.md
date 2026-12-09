# STATUS: Dr S

> **What this file is:** the one place to find where the project stands, so neither people nor AI assistants have to read the code to find out. The *what and why* are in [README.md](README.md); the folder map and commands are in [AGENTS.md](AGENTS.md). Keep this file short and true.

| | |
|---|---|
| **Last updated** | 2026-12-09, by the clinical lead (with an AI assistant) |
| **Phase** | **1: Working prototype.** The web UI (patient app and physician inbox), the MCP server, the terminal demo and the Synthea import all work end to end. The web UI has its stage design (D-23). |
| **Deadline** | **2026-12-10** (4 days from 2026-12-06). Still to confirm: time, timezone, rubric and demo format (O-1) |
| **Demo readiness** | 5 of 5 scenarios run end to end in the web UI (`uv run drs-web`), the terminal and MCP. Checked in a browser on 2026-12-06: S3 typed live in Arabic, S5 refused without an acknowledgement, then approved with one. |
| **Tests** | 130 passing (`uv run pytest`). The safety gate is 54 of 54 (`uv run pytest tests/safety -x`). |
| **Repo** | Private GitHub repo `fuzail127/dr-s`, branch `main` |

## 1. At a glance

| Area | State | Notes |
|---|---|---|
| Requirements (README v0.1) | Drafted | Waiting on the clinical lead's review |
| Folder structure and agent guide | **Done** | `AGENTS.md` (`CLAUDE.md` imports it) keeps each session's token cost low |
| Clinical rules (`rules/*.yaml`) | **Drafted; none signed off** | Red flags, monitoring, interactions, side effects, labs, bilingual messages |
| Demo scenarios S1–S5 (`scenarios/`) | **Done (draft)** | Each holds a synthetic patient, the scripted request and the expected outcome. The tests read them. |
| Engine (`src/drs/`) | **Works** | Pure functions for red flags, checks, reconciliation, routing and the recommendation; then the packet, then the pipeline |
| Physician decision and patient reply | **Works** | Critical packets need an acknowledgement; modify and reject need a note; refill length (30/60/90 or custom) and an optional appointment in the same step (D-26); everything is audited; the reply comes in the patient's language |
| MCP server (`drs-mcp`) | **Works** | 10 tools (`close_item` added), checked over stdio with a real MCP client. Validation errors reach the model with their reason. `list_patients` takes `query` and `limit` (imports can be large). |
| Terminal demo (`drs demo`) | **Works** | Prints the patient's view, the packet, the decision and the reply |
| Eval scorer (`drs eval`) | **Works** | `evals/messages.template.yaml` holds 4 examples. The real set is waiting on the clinical lead. |
| Web UI (`drs-web`) | **Works, designed (D-23)** | Patient app (choose a medicine, the request type, red-flag symptoms first, follow-up questions, free text, other and stopped medicines; Arabic right to left) and physician inbox (alerts, packets sorted critical first, queues, decisions). Scenario buttons and a reset on the home page. No login: local demo only |
| Free-text understanding by a language model | Not started | For now the MCP client (Claude) does the conversation |
| Synthea import (`drs import`) | **Works** | 143 patients generated (seed 42, ages 45–85, clock 2026-12-06), 88 imported (23 deceased, 32 with no known medicine). 388 requests over every imported medicine ran with 0 errors. Java and Synthea live in `../tools/`, outside the repo |
| Reference data (`drs refdata`, `sources/`) | **Works, all three sources loaded** | RxNorm 22/22; US labels 21/22 (gliclazide not US-marketed: "no label on file"); Saudi brands for all 22 drugs from the SFDA Drugs List page (four drugs with no KSA registration were removed, D-27). The SFDA page has no Arabic trade names, so `trade_ar` is empty |
| Pitch | **Drafted, with sourced evidence** | `docs/pitch.md` (12 references, 2026-12-08) |
| IP notes | **Drafted** | `docs/ip-notes.md` (not legal advice) |
| Backup video | Not started | |

**Clinical sign-off tracker** (nothing goes into the demo as "signed off" until it's ticked here):

| Item | File | Signed off by the clinical lead? |
|---|---|---|
| Red-flag list, terms (English and Arabic) and the emergency wording | `rules/red_flags.yaml`, `rules/messages.yaml` | no |
| Drug list and Arabic names (13 drugs added 2026-12-06 for the import, all in already-covered classes: D-18) | `rules/drugs.yaml` | no |
| Monitoring thresholds and the source for each rule (new: MON-ARB-K, MON-ARB-CREAT and the `no_routine_labs` list, D-19) | `rules/monitoring.yaml` | no |
| Lab unit conversions (mg/dL → SI) | `rules/labs.yaml` | no |
| Patient chat: follow-up questions, tappable symptoms, on-screen Arabic, and the "no prescription" → physician route | `rules/patient_chat.yaml` | no |
| Interaction and duplication table | `rules/interactions.yaml` | no |
| Side-effect rules | `rules/side_effects.yaml` | no |
| Side-effect vocabulary (patient words EN/AR → label words) | `rules/symptom_terms.yaml` | no |
| Refill lengths and appointment windows (and their Arabic) | `rules/decisions.yaml`, `rules/messages.yaml` | no |
| Ready-made patient notes, English and Arabic (D-28) | `rules/decisions.yaml` (`quick_notes`) | no |
| Number chips, "None of these" and its Arabic (D-28) | `rules/patient_chat.yaml` | no |
| Demo scenarios S1–S5 | `scenarios/` | no |

## 2. What exists (file map)

| Path | What it is |
|---|---|
| `README.md` / `STATUS.md` / `AGENTS.md` (+ `CLAUDE.md`) | What and why / where we are / how to work in the repo |
| `rules/` | Clinical content as YAML. Each rule has an `id`, a `source` and `signed_off` |
| `scenarios/S1…S5_*.yaml` | Demo patients, their requests and the expected outcomes |
| `src/drs/models.py, text.py, rules.py, data.py` | Types; English and Arabic normalisation; rule loading and validation; loading scenario and imported patients |
| `src/drs/web/` | The web UI: `app.py` (routes), `forms.py` (reading the patient form and the emergency question), `view.py` (icons, the medicine-label strength, the lab chart, clinic-local times), `templates/` and `static/` (`app.css`, bundled IBM Plex fonts with their OFL licence) |
| `src/drs/fhir_import.py` | Synthea FHIR R4 → patient files: drugs by ingredient name, labs by LOINC (converted to SI), review date from med-rec procedures |
| `src/drs/red_flags.py, checks.py, reconcile.py, routing.py, recommend.py` | The deterministic engine |
| `src/drs/packet.py, store.py, pipeline.py, decide.py` | The packet and its text rendering; JSON state and audit log in `var/`; the end-to-end flow; the physician decision (refill length, appointment, reply) |
| `src/drs/mcp_server.py, cli.py` | The MCP server (`drs-mcp`) and the terminal tool (`drs`) |
| `tests/safety/` | The 100% gate: red flags (English and Arabic), interactions in both directions, missing data |
| `tests/workflow/`, `tests/test_rules_integrity.py` | Scenarios, the decision flow, the MCP tools, the importer, rule-file consistency |
| `tests/workflow/test_web.py` | The web UI end to end: the Arabic refill loop, a tapped symptom, the critical acknowledgement, pharmacy routing, bad input |
| `tests/fixtures/synthea_patient.json` | A hand-written bundle in Synthea's shape (not a real person) |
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
| D-16 | The importer reads FHIR R4 (Synthea's default output) and **refuses any patient Synthea didn't generate** (checked by Synthea's narrative marker). Imported files must say `synthetic: true` | done, 2026-12-06 | Synthetic data only (D-4), enforced in code. FHIR R4 is also the path to a hospital's own data later |
| D-17 | A medicine outside the rule set is never dropped: it's listed in the packet as a **major** discrepancy (blocks one-click), and the red-flag screen then applies **every** rule regardless of drug class | done, 2026-12-06 | Fails closed: an unknown drug could be an anticoagulant. Over-triggers on purpose (D-13) |
| D-18 | Drugs join `rules/drugs.yaml` only in classes the rules already cover. Other classes (e.g. hydrochlorothiazide, digoxin, SGLT2) stay "outside the rule set" until the clinical lead adds rules for them | done, 2026-12-06 | A new drug inherits its class's rules; a drug in an uncovered class would look safe when it hasn't been checked |
| D-19 | A drug with no monitoring rule gets a **major** "no monitoring rule" check unless its class is in `no_routine_labs`. ARBs got placeholder rules mirroring ACE inhibitors (K+, creatinine) | done, 2026-12-06 | Before this, losartan showed no labs and no warning: a silent pass. Spironolactone, potassium chloride and gliclazide now flag until they get rules |
| D-21 | Web UI: FastAPI with server-rendered Jinja pages, no JavaScript build. It calls the same pipeline as MCP and shares `var/state.json` | done, 2026-12-06 | Fastest to build and test in four days; one engine for every screen (D-3); a Claude Desktop request appears in the web inbox |
| D-22 | A "didn't receive" request goes to the physician when the patient says the pharmacy found **no prescription** (`routes_to: physician` in `rules/patient_chat.yaml`) | proposed | Imported patients have no prescription data, so the patient's answer is the only signal. The clinical lead confirms |
| D-23 | Web UI design (unslop pass): the hospital-pharmacy counter. One pharmacy-green accent; colour only for problems (red critical, amber major, ochre minor; passed checks grey). Medicine-box labels with drawn tablet and pen glyphs and every drug name as an Arabic and English pair. One lab trend chart per packet with the monitoring rule's thresholds as bands. Patient pages in a phone frame on desktop. IBM Plex Sans, Sans Arabic and Mono bundled so the demo runs offline | done, 2026-12-06 | Look like a clinical tool, not a template; Arabic first-class. O-8 answered for now with drawn generic glyphs, no licensed pill images |
| D-24 | Temporary hosting while the domain is chosen: Render (free plan, Frankfurt), built from `Dockerfile` via `render.yaml`, auto-deploys from `main`, behind one shared password (`DRS_DEMO_PASSWORD`, set in Render only). GitHub Pages can't run the server and needs a paid plan for a private repo. Switch to Starter (about $7 a month, always on) for demo days; attach the domain later in Render | done, 2026-12-06: live at https://dr-s.onrender.com (free plan; password shared privately, never in the repo) | Cheapest way to a shareable link; the password keeps it closer to a private demo while O-9 is open. Hosted state is temporary: every deploy starts the inbox empty. Only the five scenario patients are online (Synthea `data/` is not committed) |
| D-25 | Reference data from public sources, chosen by the clinical lead: **RxNorm** (drug names and RxCUI), the **SFDA registered-drug list** (Saudi trade names) and **openFDA + DailyMed** labels (adverse reactions). Fetched only by `drs refdata` into committed snapshots in `sources/`; the engine reads them offline. Label evidence is a **minor, information-only** check: it never lowers a check, changes routing or clears a red flag, and "not in the label" never rules the drug out. Patient symptom words live in `rules/symptom_terms.yaml` (clinician-owned) | done (code), 2026-12-08; data not yet fetched | Recognised sources the judges can check; every packet cites the label version; offline demo; the clinician still owns the safety rules |
| D-26 | Physician decisions carry a **refill length** (30/60/90 days or any whole number in the allowed range) and an optional **appointment** (within 1 week / 2 weeks / 1 month / 3 months) in the same step. Options live in `rules/decisions.yaml`. An appointment creates a booking task in the care-team queue; the patient gets one combined reply. Approving a "hold and book a visit" recommendation, and `book_appointment`, always book one. The appointment box is pre-ticked when the packet asks for a review | done, 2026-12-08 | The clinical lead's request: fewer clicks per patient, and the refill length is the physician's call |
| D-27 | Removed benazepril, quinapril, lovastatin and pravastatin from `rules/drugs.yaml`: no single-ingredient product is registered in KSA. Synthea patients on them now show those medicines as "outside the rule set" (D-17, fails closed) | done, 2026-12-08 | The demo should reflect the Saudi formulary |
| D-28 | Usability pass for both sides (2026-12-09). **Patient:** the emergency-symptom list ends with "None of these" and must be answered before sending; the form comes back with everything kept if it isn't, *unless* the typed message trips the red-flag screen, which is never held back. A ticked symptom always wins over "None of these". "None" is recorded in the packet's answers. Number questions are tappable chips plus "Other" (`chips` in `rules/patient_chat.yaml`). **Physician:** ready-made notes (`quick_notes` in `rules/decisions.yaml`) are sent in the patient's language and count as the required note; typed text is still sent as written, with a warning for Arabic-reading patients; the record keeps the English. Times show in clinic time (UTC+3, `DRS_UTC_OFFSET_HOURS`) with how long each item has waited. After a decision, a "Next packet" button opens the next one in inbox order. The physician's name is remembered in a cookie (demo convenience, not authentication). MCP `record_decision` takes `quick_notes` too | done, 2026-12-09 | Fewer taps for patients; the screen proves the emergency question was seen; replies no longer mix English into Arabic; faster physician throughput without bulk approval (FR-2.5) |
| D-29 | **Integration mock-ups** to show what Dr S looks like inside a hospital's systems: an EHR-style physician workspace (`/ehr`: in-tray folders, patient banner, chart activities, Dr S embedded as a SMART on FHIR app) and an EHR-tethered patient portal (`/portal`: home tiles, medications with request buttons, messages, test results, appointments; English and Arabic). Generic hospital-software conventions, deliberately **no vendor names, logos or colours**, and every page says it is an illustrative mock-up. Same pipeline, rules, state and audit as the Dr S app: the request form, emergency screen and decision form are the same templates (`_packet_detail.html`, `_packet_decide.html`, skins in `web/skins.py`) | done, 2026-12-10 | Judges asked to picture deployment (Track 1); copying a real vendor's branding would mislead and invite trademark trouble |
| D-30 | The product is called **Wasl** (وصل, "connection"), as submitted to HIAI27. Every on-screen name and patient-facing text says Wasl; internal names (the `drs` package and commands, the `dr-s` repo, file paths) stay, so the live deploy is unaffected | done, 2026-12-10 | Name chosen by the clinical lead; on-screen text must match the submission |
| D-20 | What Synthea doesn't have stays unknown, never invented: no dispensing record ("not connected", minor), no prescription expiry or refills (minor, never "valid"), review date only from Synthea's medication-reconciliation procedures | done, 2026-12-06 | Honesty rule (README §6) |

## 4. Open questions and blockers

| ID | Question | Owner | Blocks |
|---|---|---|---|
| O-1 | Competition: deadline **2026-12-10** (given). Still open: time, timezone, name, rubric, demo format and length | both | scoping |
| O-2 | ~~Stack~~ (D-11). Still open: will the web UI call a language model API directly (and which one), or rely on MCP clients only? | engineering lead | free-text understanding in the UI |
| O-3 | Which drugs the demo covers (currently: ACE inhibitor, CCB, metformin, statin, warfarin, insulin and sulfonylurea, plus ibuprofen as OTC) | clinical lead | rules |
| O-4 | Thresholds and sources; the final red-flag list and its Arabic terms; the emergency wording; whether to show 997, 911 or both; a mental-health line for the crisis message | clinical lead | sign-off |
| O-5 | ~~Published figures for the pitch~~: done 2026-12-08, 12 sourced references in `docs/pitch.md`. Still to add: author lists for refs 4 and 9 from the PDFs | clinical lead | |
| O-6 | ~~GitHub access for the clinical lead~~: added by the engineering lead on 2026-12-06 | done | |
| O-7 | Physician packet language: English only, or both? | clinical lead | inbox UI |
| O-8 | ~~Pill images (licensed) or generic icons?~~ Generic glyphs drawn in code for now (D-23). Revisit only if a pharmacy image licence turns up | both | FR-1.1 UI |
| O-9 | **IP:** a founders' agreement; reading the competition's IP terms; deciding whether to seek a priority filing *before* the demo (docs/ip-notes.md) | both | the public demo |
| O-10 | Arabic review of `rules/messages.yaml` and the Arabic red-flag terms | clinical lead | the demo |
| O-12 | ~~Network access and SFDA data~~ (done 2026-12-08). Still open: review `rules/symptom_terms.yaml` | clinical lead | label evidence and Saudi brands in the demo |
| O-11 | ~~Synthea~~: done 2026-12-06. Temurin JRE 21 and the Synthea jar (checksums verified) are in `../tools/`. Still open: medicines Synthea gives often but we have no rules for (metoprolol 37 patients, nitroglycerin 36, clopidogrel 36, hydrochlorothiazide 26, aspirin 8). Clopidogrel or aspirin with warfarin is a bleeding risk worth a rule | clinical lead | wider rule coverage |

## 5. Next steps (in order)

Deadline 2026-12-10. Suggested days:

1. **12-07 to 12-08, engineering lead:** the web UI is designed (D-23); rehearse the pitch flow on it and put a temporary live copy online while the domain is chosen. Optionally show it through Claude Desktop too. Build nothing new that the demo doesn't need.
2. **By 12-08, clinical lead:**
   - review `rules/*.yaml` (including D-17 to D-19) and `scenarios/`;
   - answer O-3, O-4, O-7 and O-10;
   - write `evals/messages.yaml` (30–50 messages) **before** anyone tunes the rules, and run `uv run drs eval evals/messages.yaml`.
3. **Both, now:** O-9 (IP has to be settled before any public demo) and the rest of O-1.
4. **Optional, clinical lead:** rules for the commonest uncovered Synthea medicines (O-11).
5. **Optional:** a language-model layer that turns free text into structured answers. It must never change routing or red flags (D-5).
6. **12-09:** time S2 by hand vs. with the packet (docs/pitch.md). Rehearse. Record the backup video.

## 6. Risks

| ID | Risk | Mitigation |
|---|---|---|
| R-1 | Four days (deadline 2026-12-10) and two people | P0 only: the web UI next; Synthea and the language model are optional. Claude Desktop as a fallback demo (it works now); the backup video |
| R-2 | Synthea is US-centric: US names and cities, no Arabic names, US drug products | The demo leads with the hand-authored Saudi scenarios; imported patients show breadth only |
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

- **2026-12-08 (1)**:
  - `docs/pitch.md`: new "Published evidence" section with 12 Vancouver references (O-5), each figure checked against its source. Includes two Saudi studies and the Ong 2025 co-pilot result behind D-1.
  - Docs only; 93 tests still pass.
- **2026-12-08 (2)**:
  - Reference data (D-25): `src/drs/refdata/` (fetch, sfda, lookup, cli), `drs refdata fetch | sfda | show`, `rules/symptom_terms.yaml` (20 symptoms, EN/AR patient words mapped to label words), `sources/README.md`.
  - Side-effect packets now add a minor "listed / not found in the official label" check with a label excerpt and the DailyMed link. Packets and the MCP medication list show the RxCUI, Saudi brands and label link when on file.
  - A fetch that gets nothing leaves the old snapshot in place. New dependency: openpyxl (reads the SFDA Excel file).
  - 103 tests (10 new); safety gate 54 of 54. No data fetched yet (O-12).
- **2026-12-08 (3)**:
  - Fetched RxNorm (26/26) and openFDA/DailyMed labels (25/26; gliclazide not US-marketed) into `sources/`.
  - Label search now tries a drug's `label_name` (new optional field in `rules/drugs.yaml`) and RxNorm ingredients, and prefers our listed brands, so human insulin uses Humulin, not the inhaled Afrezza label.
  - Bruising now also matches label "bleeding"/"hemorrhage" (warfarin's section otherwise reported it "not found").
- **2026-12-08 (4)**:
  - SFDA removed the Excel download, so `drs refdata sfda` (no file) now reads the public Drugs List page (sfda.gov.sa/en/drugs-list) with one scientific-name search per drug (`src/drs/refdata/sfda_web.py`). It reads the public page only, not the keyed web service behind it. A downloaded .xlsx/.csv still works.
  - Brand names are cut from trade names ("METFOR 850 MG TAB" -> Metfor); combinations and IV solutions are left out. Packets show the brands listed in `rules/drugs.yaml` first, then those with the most registered products.
  - 105 tests; safety gate 54 of 54.
- **2026-12-08 (5)**:
  - Removed four drugs not registered in KSA (D-27).
  - Refill length and "also book an appointment" in the physician's decision (D-26): `rules/decisions.yaml`, `src/drs/decide.py` (decision code moved out of `pipeline.py`), the packet page form, MCP `record_decision(supply_days, appointment)`, three new bilingual messages. Checked in a browser.
  - 121 tests (16 new); safety gate 54 of 54.
- **2026-12-09**:
  - Pushed the 2026-12-08 work to `main` (the Claude GitHub App now has access).
  - Dockerfile now copies `sources/`, so the live demo has the reference data.
- **2026-12-10**:
  - Integration mock-ups (D-29): `/portal` (patient portal) and `/ehr` (EHR workspace), `web/integration.py`, `web/skins.py`, `static/mock.css`, `templates/ehr_*.html`, `templates/portal_*.html`. Packet page split into `_packet_detail.html` and `_packet_decide.html`; request, sent and patient pages take their frame from the skin. `/inbox/close` accepts a same-site `next`. Links from the main app's top bar.
  - Walked through in a browser: portal request in Arabic and English, EHR approval with 60 days and an appointment, the reply and appointment notice back in the portal, and the chest-pain emergency path into the EHR's urgent folder.
  - 148 tests (18 new); safety gate 54 of 54.
  - Renamed the on-screen product to Wasl (D-30): templates, portal text (وصل in Arabic), the password prompt, the reconciliation message.

- **2026-12-06 (6)**:
  - Hosting setup (D-24): `Dockerfile`, `render.yaml`, an optional shared password (`src/drs/web/access.py`, off unless `DRS_DEMO_PASSWORD` is set), `/healthz`, and `DRS_HOST`/`PORT` support in `drs-web`.
  - Checked over HTTP with the hosted settings: no password or a wrong one gets 401, the right one 200, `/healthz` open. The Docker image itself is first built by Render.
  - Live at https://dr-s.onrender.com: `/healthz` answers, and every page asks for the password.
  - 93 tests; safety gate 54 of 54.

- **2026-12-06 (5)**:
  - Web UI redesigned with the unslop process (D-23): a demo console home page; the patient app in a phone frame with medicine-box labels; a physician inbox with a side rail per queue; the packet with the recommendation and decision pinned beside it and an eGFR or INR trend chart drawn against the rule thresholds.
  - Arabic: `dir` and `lang` on the page and on the phone, doses isolated in `<bdi>`, logical CSS properties, line height 1.7, mirrored arrows.
  - IBM Plex fonts bundled in `src/drs/web/static/fonts/` (about 210 KB, OFL). Copy: no trailing periods on short strings.
  - Checked in a browser at desktop and phone width, English and Arabic. 92 tests; safety gate 54 of 54.

- **2026-12-06 (4)**:
  - Web UI (`uv run drs-web`): patient app and physician inbox, checked in a browser. Chat content lives in `rules/patient_chat.yaml`.
  - Synthea: Java and Synthea downloaded (checksums verified), 143 patients generated, 88 imported.
  - Import fixes from the real data: acetaminophen = paracetamol, premixed insulin dose, ALT unit `[iU]/L`.
  - `close_item` (MCP and UI), demo reset, and "no prescription" routing to the physician (D-22).
  - 92 tests; safety gate 54 of 54. The clinical lead now has repo access.

- **2026-12-06 (3)**:
  - Deadline set: 2026-12-10.
  - Synthea importer (`drs import`, `src/drs/fhir_import.py`), checked against Synthea's exporter source and module files. Also `drs try <patient> [medication]`.
  - Fail-closed fixes found while building it (D-17 to D-20): unknown medicines, missing monitoring rules, unknown prescription status (it used to print "valid until None") and missing dispensing data are now all flagged.
  - 84 tests; safety gate 54 of 54.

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
