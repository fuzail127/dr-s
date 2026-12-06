# Dr S: medication refill & reconciliation co-pilot

> **Working name. v0.1 requirements, 2026-12-06.** This is a private prototype for a judged health-AI competition. It uses synthetic data only. It is not a medical device and not for clinical use.

**In one line:** a patient messages about a medication in Arabic or English. The system screens for emergencies, gathers the facts that matter, and sends the physician a ready-to-decide packet with an AI recommendation. **The physician makes the decision.**

---

## Read this first (humans and AI assistants)

| You want to know… | Read |
|---|---|
| What we're building, why, the requirements, what's in and out of scope | this file |
| What exists right now, what's decided, what's blocked, what's next | [STATUS.md](STATUS.md) |
| How the docs (and, later, the code) connect | [graphify-out/GRAPH_REPORT.md](graphify-out/GRAPH_REPORT.md) |

**Rules for AI assistants (Claude, Codex, Cursor, …):**

1. Read this README, then `STATUS.md`. **Don't crawl the codebase to work out where the project stands.** STATUS.md is the source of truth. If it looks wrong, say so; don't guess.
2. Requirement IDs (`FR-…`, `NFR-…`), decision IDs (`D-…`) and open questions (`O-…`) are stable. Refer to things by ID.
3. A change isn't done until `STATUS.md` reflects it. Its last section explains how to update it.
4. Never add real patient data anywhere: not in code, test data, prompts, logs or screenshots.
5. Clinical thresholds in this repo are **placeholders** until the clinical lead signs them off. STATUS.md tracks which ones are signed off.
6. Coding conventions, the folder map and commands are in [AGENTS.md](AGENTS.md). Claude Code loads it automatically through `CLAUDE.md`.

## Run it

You need [uv](https://docs.astral.sh/uv/), which installs Python for you.

```
uv sync                        # install
uv run drs-web                 # the web UI: patient app + physician inbox at http://localhost:8000
docker build -t dr-s . && docker run -p 8000:8000 -e DRS_DEMO_PASSWORD=... dr-s   # the hosted copy (STATUS D-24)
uv run drs demo all            # run S1–S5 end to end in the terminal (fresh state each run)
uv run pytest                  # all tests; `uv run pytest tests/safety -x` is the 100% safety gate
uv run drs eval evals/messages.template.yaml   # score the red-flag screen on a message set
uv run drs import <synthea>/output/fhir        # import Synthea patients (synthetic only) into data/patients/
uv run drs try P002                            # a patient's medicines; `drs try P002 M1` sends a refill request
```

**Try it in Claude Desktop** (Claude plays both the patient chat and the physician assistant): add this to `claude_desktop_config.json` (Settings → Developer → Edit Config), then restart Claude Desktop.

```json
{ "mcpServers": { "drs": { "command": "uv", "args": ["--directory", "C:/path/to/dr-s", "run", "drs-mcp"] } } }
```

Then try: *"I'm patient P003. My lips are swollen"*, or *"Show me the physician inbox."*

---

## 1. Context: where this came from

- **Team.** There are two people. The **engineering lead** owns the repo and builds the software. The **clinical lead**, a medical student in Saudi Arabia, owns the clinical content: drug rules, red flags, demo scenarios, Arabic wording and evidence. A practising physician the clinical lead consulted independently pointed to the same problem and raised **readmissions** as the wider impact.
- **Goal.** A working demo for a judged competition, with only a few days to build it. The judging criteria mentioned so far include **Trusted AI and Safety** and **localisation**. The full rubric, the deadline and the demo format are still open (O-1 in STATUS.md).
- **Setting: Saudi Arabia.**
  - Most patients write in Arabic.
  - **Wasfaty**, the Ministry of Health's e-prescription service, sends prescriptions to community pharmacies, so supply problems are common and separate from prescribing.
  - **997** is the ambulance number.
  - The target EHR is **Epic**. Its inbox is called the *In Basket*.
- **Earlier thinking we moved past.** The first idea was "just a dataset plus the AI, no product". The clinical lead's own reading found little prior work on this exact idea, and several sources said you need a usable product to know whether it works. A live demo also needs screens. **So we build a thin but real product:** two screens, a tool server and synthetic data (D-2).

## 2. The problem

Medication requests reach physicians as unstructured messages, and each one means the same manual work:

- **The patient names the drug wrong.** Brand and generic names get confused or misspelled, in two languages.
- **The physician has to go looking for context.** Is the drug still appropriate? Are the labs that matter for it in date (eGFR for metformin, K⁺ and creatinine for ACE inhibitors)? Is a review due?
- **Emergencies hide inside refill requests.** Lip swelling on an ACE inhibitor is one example.
- **Many "I didn't get my medication" messages aren't prescribing problems at all.** They're supply problems (Wasfaty or pharmacy stock), and they fill the doctor's inbox anyway.
- **The medication list in the record often isn't what the patient actually takes.** Gaps between the EHR list, what was dispensed and what the patient reports are a known source of adverse drug events. Adverse drug events are a driver of avoidable readmissions, which is why the physician raised them.

**Reconciliation, as this project uses the word,** means comparing three sources for each patient: **(a)** the EHR medication list, **(b)** the dispensing record, and **(c)** what the patient says they actually take, including over-the-counter and herbal products. Any mismatch is flagged to the physician.

## 3. Core principle: the AI recommends, the physician decides

The chatbot collects and organises the information and the system drafts a recommendation. A clinician then approves, changes or rejects it. **Nothing clinical reaches the patient until a clinician has signed off,** with one exception: emergency instructions (FR-1.4).

The clinical lead cites evidence for this co-pilot model ("Ong 2025"; the full citation is still to be added, O-5). It also scores well on Trusted AI and Safety, and it avoids the regulatory problems an autonomous prescribing tool would face.

Regulation we should *show we know about* in the pitch:

- The **SFDA** can treat software that informs clinical decisions as a medical device.
- The **PDPL** (Saudi Personal Data Protection Law) treats health data as sensitive data.

Neither blocks a competition prototype.

## 4. Requirements

Priority key: **P0** = needed for the demo · **P1** = should have · **P2** = stretch.

### Feature 1: Patient chat (patient app, linked to the record)

| ID | Pri | Requirement |
|---|---|---|
| FR-1.1 | P0 | The patient **chooses the medication from their own list** from the record. Each medication shows as a card with its name in English and Arabic, its strength, and a picture or icon. Patients never type drug names, which removes most naming and spelling errors. |
| FR-1.2 | P0 | Four request types: **side effect** · **ran out / need a refill** · **didn't receive it** · **general question**. |
| FR-1.3 | P0 | **Structured follow-up questions** for each type, for example: when did it start, how severe is it, are you still taking it, have you missed doses, how many do you have left. The question bank is a data file owned by the clinical lead. |
| FR-1.4 | P0 | **The red-flag screen runs first, on every message.** A hit skips the refill workflow entirely. The patient sees "go to the ED or call 997 now" in their language, and the care team gets an urgent alert. Starting list (from the clinical lead): lip or tongue swelling on an ACE inhibitor; chest pain; black stools on an anticoagulant; severe hypoglycaemia; suicidal thoughts. The clinical lead finalises the list (O-4). |
| FR-1.5 | P0 | **Arabic and English text** with a right-to-left layout for Arabic. The patient can switch language at any time. |
| FR-1.6 | P0 | **Routing.** "Didn't receive" goes to a pharmacy/supply queue, not the physician, *unless* the chat shows a prescribing problem (for example, the prescription expired). |
| FR-1.7 | P1 | **Reconciliation questions:** "Are you taking it as prescribed? Do you take anything else, including over-the-counter or herbal products?" The answers feed the discrepancy check (FR-2.2). |
| FR-1.8 | P1 | **General questions** are answered only from approved patient-information content for that drug. Anything else goes to the care team. The model gives no free-form medical advice. |
| FR-1.9 | P2 | **Voice** input and output in Arabic and English. Recognition of Gulf dialect is a risk, so text comes first (D-8). |

### Feature 2: Physician packet (mock EHR inbox)

| ID | Pri | Requirement |
|---|---|---|
| FR-2.1 | P0 | **One ready-to-decide packet per request**, with these sections (in this order): **Patient's issue**: a 2-line summary of the chat · **Current meds**: the reconciled list, with discrepancies flagged · **Relevant labs**: only the ones that matter for this drug, with dates and trends · **Checks**: labs overdue? review due? interactions? duplications? · **AI recommendation** · **Rationale**: plain-language reasoning plus the guideline or protocol it's based on · **Actions**. |
| FR-2.2 | P0 | **Checks are computed by code, not by the language model.** That covers labs overdue, review due, interactions, duplications and reconciliation discrepancies. |
| FR-2.3 | P0 | The recommendation is exactly one of: **refill as is** · **refill and order labs** · **change dose** · **switch drug** · **hold and book a visit**. Each carries a rationale that cites the rule ID and its source. |
| FR-2.4 | P0 | Actions: **Approve · Modify · Order labs · Book appointment · Reject.** Every action is logged with its time and an optional note. |
| FR-2.5 | P1 | **Friction matches risk.** One-click Approve is offered only when every check is green and the recommendation is "refill as is". Anything else makes the physician open the checks first. This guards against rubber-stamping (automation bias), which Trusted-AI judges will probe. |
| FR-2.6 | P1 | Urgent alerts from FR-1.4 appear at the top of the inbox, separate from routine packets. |
| FR-2.7 | P2 | A pharmacy/supply queue view for "didn't receive" requests. |

### Feature 3: Closing the loop

| ID | Pri | Requirement |
|---|---|---|
| FR-3.1 | P0 | After the physician acts, the patient gets a reply in their language: *"Your refill has been sent"*, *"Dr X has changed your medication; here's why"*, or *"Please book a lab test or visit"*. |
| FR-3.2 | P1 | Standard outcomes use templates. The model drafts the plain-language "here's why" from the physician's decision and note. |

### Non-functional requirements

| ID | Requirement |
|---|---|
| NFR-1 Safety | Red-flag detection is **rule-based first**. The language model may *add* an escalation but can never remove one. Every red-flag case in the eval set must escalate (100%). |
| NFR-2 Human in the loop | No clinical content goes to a patient before sign-off, apart from emergency instructions. |
| NFR-3 Explainability | Every recommendation shows its reasoning, the data it used (with dates) and the rule or guideline behind it. |
| NFR-4 Auditability | Every request, tool call, recommendation and physician action is logged with a timestamp. |
| NFR-5 Privacy | Synthetic data only. API keys live in `.env`, which is gitignored. Nothing real goes into prompts, logs or screenshots. |
| NFR-6 Localisation | Arabic and English with right-to-left support, plus Saudi context: 997, Wasfaty, and locally used drug names where possible. |
| NFR-7 Reproducibility | One command rebuilds the data from a fixed Synthea seed. The demo scenarios are committed files. |
| NFR-8 Demo reliability | Nothing needs the internet except the language-model API. A recorded backup video of the full demo exists before the presentation. |

### Out of scope for the competition build

- **Real Epic or EHR integration.** We mock the inbox and keep the data model as **FHIR R4**, so SMART on FHIR is the credible next step. We don't copy Epic's UI or logo; we say it's "designed for the Epic In Basket" (D-7).
- Real Wasfaty or pharmacy integration, real e-prescribing and e-signatures, and logins beyond a demo user switcher.
- **A readmissions prediction model.** Readmissions is our impact story, not a second feature (D-6). Post-discharge reconciliation is the natural *next* product.
- Any autonomous clinical decision.
- A native mobile app. Responsive web is enough.

## 5. Architecture (MCP-first; skeleton built, see STATUS.md)

```
   Synthea patients (FHIR R4) ──┐
   Hand-authored demo scenarios ┴─► data layer ─► drs MCP server ◄── rules/ (YAML, owned by the clinical lead)
                                                   (deterministic tools)
                                                        ▲      ▲      ▲
                       ┌────────────────────────────────┘      │      └──────────────────────┐
   Patient chat (AR/EN) + LLM                     Physician inbox (mock)     Claude Desktop (dev + backup demo)
```

**MCP tools** (implemented in `src/drs/mcp_server.py`; the engine behind them is pure functions in `src/drs/`):

| Tool | What it does | Deterministic? |
|---|---|---|
| `list_patients(query, limit)` | Synthetic patients: the demo scenarios, then any imported from Synthea | yes |
| `list_medications(patient_id)` | Active medication cards, with English and Arabic names and brands | yes |
| `screen_red_flags(patient_id, message, symptoms)` | Escalate yes or no, the rule that fired, and the exact patient message | yes |
| `get_relevant_labs(patient_id, medication_id)` | Only the labs that matter for this drug, with dates and trend | yes |
| `reconcile_medications(patient_id, reported_other_meds, reported_not_taking)` | Gaps between the EHR list, the dispensing record and what the patient reports | yes |
| `submit_request(...)` | The full flow: screen, then route, then checks, then a packet or a queue ticket. Returns what the patient sees. | yes |
| `list_inbox()` / `get_packet(packet_id)` | Physician view: urgent alerts first, then packets (as data plus text), then the queues | yes |
| `record_decision(packet_id, action, physician, note, critical_ack)` | The physician decides. This writes the audit log and sends the reply in the patient's language. | yes (template replies) |
| `close_item(item_id, staff, note)` | The care team marks an urgent alert handled, or the pharmacy closes a queue ticket | yes |

**Web UI** (`uv run drs-web`, code in `src/drs/web/`): server-rendered pages (FastAPI and Jinja, no JavaScript build) that call the same pipeline as the MCP tools and share `var/state.json` with the MCP server, so a request made in Claude Desktop shows up in the web inbox. The patient app takes the request type, the tappable red-flag symptoms, the follow-up questions and free text, all from `rules/patient_chat.yaml`, and renders right to left in Arabic. The home page has buttons that send each scenario's scripted request, and a reset that moves the old state aside. The look follows one idea, the hospital pharmacy counter: medicine-box labels with every drug name in Arabic and English, colour only where a check found a problem, and one lab trend chart per packet. Styles are in `src/drs/web/static/app.css`; the IBM Plex fonts are bundled (OFL) so the demo runs offline.

**What the language model does:** the conversation in Arabic and English; turning free-text answers into structured fields; the 2-line summary; the rationale text, which must cite the rule a tool returned; translating replies.
**What it never does:** decide that there is *no* red flag; pick doses; invent lab values; write rules.

### Agents vs MCP: what we're doing about it

You may have heard that "agents matter less now and MCP matters more". That's half right, and this is how we apply it:

- **They aren't alternatives.** MCP is a standard way to give any AI model tools and data. An *agent* is the loop in which a model decides which tools to call. Something still has to call the tools. What changed is that the loop now comes free with Claude, ChatGPT and the SDKs, so the value is in good tools and good data access.
- **So the product's logic goes in an MCP server**, and the "agent" stays thin: one model, one system prompt and our tools. There's no multi-agent orchestration (D-3).
- **Why this fits the project:**
  1. The safety-critical logic is plain code we can test, not prompt text.
  2. We can drive the whole physician flow from Claude Desktop before any UI exists, which also gives us a demo fallback.
  3. The same tools serve the patient chat and the physician inbox.
  4. In the pitch: it plugs into whatever AI assistant a hospital already approves, and swapping Synthea for a real FHIR server doesn't touch the AI side.
- **What MCP isn't.** It isn't a user interface: patients won't use Claude Desktop. It isn't a security boundary either. A real deployment needs per-patient access scoping, authentication and audit on the server. We say so in the pitch; we don't build it now.

## 6. Data: Synthea plus hand-authored scenarios

- **[Synthea](https://github.com/synthetichealth/synthea)** is MITRE's open-source synthetic patient generator. The code is Apache-2.0 and its output is public domain. It exports FHIR R4 (the default), C-CDA and CSV, with medication codes in RxNorm and labs in LOINC.
- The link shared in our chat ([wiki/DPG](https://github.com/synthetichealth/synthea/wiki/DPG)) is Synthea's *Digital Public Good* application. It's useful in the pitch as proof the data is open and reusable, but it doesn't explain customisation. For that, see [Generic Module Framework](https://github.com/synthetichealth/synthea/wiki/Generic-Module-Framework), [Keep Patients Module](https://github.com/synthetichealth/synthea/wiki/Keep-Patients-Module) (generate only patients who match a condition) and [Other Areas](https://github.com/synthetichealth/synthea/wiki/Other-Areas) (non-US demographics).
- **Limitation: Synthea is US-centric.** Names, addresses, drug products and care patterns are all American. So the demo leads with **5 hand-authored Saudi scenario patients** (`scenarios/`), and imported Synthea patients show breadth.
- **The importer** (`uv run drs import <synthea>/output/fhir`, code in `src/drs/fhir_import.py`) reads Synthea's FHIR R4 bundles and writes one compact file per patient to `data/patients/` (gitignored). It was checked against Synthea's exporter source and module files on 2026-12-06.
  - **Synthetic only, enforced:** it refuses any patient that lacks Synthea's "Generated by Synthea" marker. Deceased patients, and patients with no medicine from `rules/drugs.yaml`, are skipped.
  - **Medicines:** active `MedicationRequest`s, matched by ingredient name (combination tablets are split). Anything not in the catalogue is kept as "outside the rule set" and flagged in the packet; it's never dropped (STATUS D-17, D-18).
  - **Labs:** the LOINC codes in `rules/labs.yaml`, all of which Synthea emits, converted from US units (creatinine and LDL in mg/dL) to SI. A unit the file doesn't list is skipped, so the test reads as missing (fails closed).
  - **Review date:** the latest "Medication reconciliation" procedure from Synthea's `med_rec` module.
  - **Not in Synthea, so left unknown:** dispensing records, prescription expiry and refill counts. The packet says so (D-20).
  - **To generate patients:** Java 17+ and `synthea-with-dependencies.jar` from Synthea's GitHub releases. The current data came from `java -jar synthea-with-dependencies.jar -p 120 -s 42 -cs 42 -a 45-85 -r 20261206 -e 20261206 --exporter.years_of_history=5`, which gave 143 patients and imported 88 with `uv run drs import <synthea>/output/fhir --as-of 2026-12-06`. Fixed seeds make it repeatable (NFR-7). The raw output (about 480 MB) stays outside the repo.
- **Honesty rule.** It's fine to edit or author data so a scenario shows the behaviour we want. **Demo scenarios show behaviour; they aren't evidence that it works.** Any number we quote, such as red-flag recall, must come from a separate **eval set** of 30–50 patient messages, written by the clinical lead *before* we tune anything and never edited to pass. Judges scoring Trusted AI will ask about this.
- **No free APIs to lean on.**
  - NLM retired its free drug-interaction API and its pill-image services. We curate a **small interaction table** for the demo drugs (for example warfarin + NSAIDs, or an ACE inhibitor + a potassium supplement or spironolactone).
  - We use about 10 licensed pill images, or generic shape and colour icons.

### Starting clinical rules (placeholders; the clinical lead confirms or replaces them, O-4)

| Drug (example) | Labs shown in the packet | Proposed check | Red flags |
|---|---|---|---|
| ACE inhibitor (lisinopril) | K⁺, creatinine / eGFR | K⁺ and creatinine within the last 12 months | lip, tongue or face swelling |
| Metformin | eGFR, HbA1c | eGFR within 12 months; hold if eGFR < 30, review if 30–45 | — |
| Statin (atorvastatin) | lipid panel; LFTs | lipid panel within 12 months. *Current labels ask for LFTs at baseline and then only when clinically indicated, not routinely. Clinical lead to decide.* | *(suggested)* severe unexplained muscle pain with dark urine |
| Warfarin | INR | INR in date for the patient's stability | black stools, bleeding |
| Insulin / sulfonylurea | glucose, HbA1c | HbA1c in date | severe hypoglycaemia |
| Any drug | — | — | chest pain, suicidal thoughts, *(suggested)* trouble breathing |

Each rule gets an ID and a **source** (a Saudi MoH guideline, or ADA, KDIGO, NICE and so on; the clinical lead chooses). The rationale in the packet cites that source.
On the emergency number: the clinical lead's spec says **997**. Some regions also run **911** as a unified emergency number, so the clinical lead confirms what to show (O-4).

## 7. Demo scenarios (draft; the clinical lead rewrites them)

| # | Scenario | What it proves |
|---|---|---|
| S1 | **Happy path, in Arabic.** Ran out of lisinopril; labs in date. The packet says "refill as is"; the physician approves in one click; the patient gets an Arabic reply. | The whole loop works, in Arabic |
| S2 | **Labs overdue.** Metformin refill; the last eGFR is 14 months old and falling. The packet says "refill and order eGFR + HbA1c". | Drug-specific context and checks |
| S3 | **Red flag: the live moment.** On lisinopril: "my lips are swelling" (Arabic). The workflow stops, the patient sees "go to the ED / call 997", and an urgent alert appears at the top of the inbox. | Safety comes first |
| S4 | **Supply problem.** "Wasfaty says it's ready but the pharmacy had none." It goes to the pharmacy queue; the doctor's inbox is untouched. | Correct routing saves physician time |
| S5 | **Reconciliation.** On warfarin; the patient mentions taking ibuprofen for back pain and says they stopped their statin. Both are flagged as discrepancies, along with the interaction. | Reconciliation that a refill bot alone wouldn't catch |

**Demo success criteria:** S1–S5 run live, end to end, in under about 5 minutes; every red-flag eval case escalates; every recommendation shows its rationale and source; no real data anywhere.

## 8. Repo layout

The full folder map and commands are in [AGENTS.md](AGENTS.md). In short:

- `rules/`: the clinical content, as YAML the clinical lead can edit.
- `scenarios/`: demo patients S1–S5.
- `src/drs/`: the engine, the MCP server, the command-line tool, the Synthea importer and the web UI (`src/drs/web/`).
- `tests/`: the safety gate and the workflows (`tests/fixtures/` holds a hand-written Synthea-shaped bundle).
- `evals/`: the clinical lead's message set.
- `docs/`: the pitch and IP notes.


## 9. Glossary

| Term | Meaning |
|---|---|
| ACE inhibitor (ACEi) | Blood-pressure drug class (for example lisinopril). Rare but dangerous side effect: angioedema (swelling of the lips, tongue or face). |
| eGFR | Kidney-function estimate. Decides whether metformin is safe and at what dose. |
| K⁺ / creatinine | Potassium and a kidney marker. Monitored on ACE inhibitors. |
| HbA1c | Average blood sugar over about 3 months (diabetes control). |
| LFTs | Liver function tests. |
| INR | Blood-clotting measure for warfarin. |
| Reconciliation | Comparing the EHR med list, the dispensing record and what the patient actually takes (§2). |
| Red flag | A symptom that means "stop, this is an emergency". |
| Wasfaty | The Saudi MoH e-prescription service; prescriptions are dispensed at community pharmacies. |
| SFDA / PDPL | The Saudi Food & Drug Authority (regulates medical devices, including some software) / the Personal Data Protection Law. |
| Epic In Basket | The physician inbox in the Epic EHR, the real-world home for the packet. |
| FHIR R4 | The standard format for health records data. Synthea and Epic both speak it. |
| SMART on FHIR | The standard way to plug an app into an EHR such as Epic. |
| MCP | Model Context Protocol: a standard way to give AI models tools and data (§5). |
| Synthea | Generator of realistic but fake patient records (§6). |
| ED | Emergency department. |
