# Graph Report - dr-s  (2026-12-06)

## Corpus Check
- 55 files · ~32,711 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 10 file(s) not represented in the graph (top: .woff2 5, (none) 4, .lock 1)

## Summary
- 1148 nodes · 1801 edges · 97 communities (93 shown, 4 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 139 edges (avg confidence: 0.9)
- Token cost: 14,000 input · 17,000 output

## Graph Freshness
- Built from commit: `cb160ae5`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Scenario S5 Reconciliation
- Scenario S1 Happy Path
- Scenario S2 Labs Overdue
- Red-Flag Screen & Test Fixtures
- Scenario S3 Red Flag
- Store
- Scenario S4 Supply Problem
- Bilingual Patient Messages
- create_app
- Lab Definitions (LOINC)
- MCP Server Tools
- Refill Checks Engine
- Data Models
- Physician Packet (spec)
- Drug Rules & Replies (spec)
- Interaction Rules
- Monitoring Rules
- Pipeline & Recommendation
- Project Status & Delivery
- Patient Chat & Routing (spec)
- Reconciliation Drugs (spec)
- Red-Flag Rules
- symptoms
- Red-Flag Safety (spec)
- Trusted AI & Evidence
- Side-Effect Rules
- fhir_import.py
- Pitch: why a hospital needs Dr S
- Synthetic Data & Privacy
- cli.py
- Eval Template
- Reconciliation & Readmissions
- Drug Catalogue
- Ibuprofen Entry
- Paracetamol Entry
- Repo & Team Setup
- Amlodipine Entry
- Atorvastatin Entry
- Lisinopril Entry
- Metformin Entry
- EHR Integration Path
- Gliclazide Entry
- Losartan Entry
- Potassium Chloride Entry
- Ramipril Entry
- Spironolactone Entry
- Warfarin Entry
- Package Root
- IP notes: can we stop a hospital copying this?
- Agent guide: dr-s
- insulin_human
- naproxen
- insulin_lispro
- rosuvastatin
- telmisartan
- valsartan
- benazepril
- enalapril
- irbesartan
- lovastatin
- pravastatin
- quinapril
- simvastatin
- data.py
- options
- options
- questions
- patient_chat.yaml
- rules.py
- side_effect
- ui
- app.py
- answer_yes
- ask_about
- back
- call_997
- store.py
- my_medicines
- no_messages
- not_covered
- not_taking
- test_interactions.py
- access.py
- other_meds
- reference
- send
- symptoms_now
- test_web.py
- what_help
- services
- not_received
- answer_no
- change_type
- this_week
- today
- tell_more

## God Nodes (most connected - your core abstractions)
1. `Patient` - 30 edges
2. `create_app()` - 27 edges
3. `Store` - 27 edges
4. `drugs` - 27 edges
5. `PatientRequest` - 25 edges
6. `submit_request()` - 24 edges
7. `drug()` - 23 edges
8. `make_patient()` - 21 edges
9. `Medication` - 20 edges
10. `drs MCP Server (deterministic tools)` - 19 edges

## Surprising Connections (you probably didn't know these)
- `test_hosted_copy_needs_the_shared_password()` --calls--> `create_app()`  [EXTRACTED]
  tests/workflow/test_web.py → src/drs/web/app.py
- `make_patient()` --uses--> `Medication`  [INFERRED]
  tests/conftest.py → src/drs/models.py
- `make_patient()` --uses--> `Patient`  [INFERRED]
  tests/conftest.py → src/drs/models.py
- `_submit()` --uses--> `PatientRequest`  [INFERRED]
  tests/safety/test_missing_data.py → src/drs/models.py
- `test_unknown_medication_fails_loudly()` --uses--> `PatientRequest`  [INFERRED]
  tests/safety/test_missing_data.py → src/drs/models.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **drs MCP Server Deterministic Tool Suite** — readme_drs_mcp_server, readme_list_medications, readme_screen_red_flags, readme_get_relevant_labs, readme_run_refill_checks, readme_reconcile_medications, readme_route_request, readme_create_packet, readme_record_decision, readme_draft_patient_reply [EXTRACTED 1.00]
- **Proposed Demo Drug Set (O-3)** — status_o_3, readme_ace_inhibitor, readme_metformin, readme_atorvastatin, readme_warfarin, readme_insulin_sulfonylurea [EXTRACTED 1.00]
- **Safety and Human-in-the-Loop Guardrails** — readme_ai_recommends_physician_decides, readme_nfr_1, readme_nfr_2, readme_fr_2_2, readme_fr_2_5, readme_llm_role_boundaries, status_d_1, status_d_5 [INFERRED 0.85]

## Communities (97 total, 4 thin omitted)

### Community 0 - "Scenario S5 Reconciliation"
Cohesion: 0.04
Nodes (46): doses_left, missed_doses, still_taking, as_of, demo_decision, action, critical_ack, physician (+38 more)

### Community 1 - "Scenario S1 Happy Path"
Cohesion: 0.05
Nodes (42): doses_left, missed_doses, still_taking, as_of, demo_decision, action, physician, expected (+34 more)

### Community 2 - "Scenario S2 Labs Overdue"
Cohesion: 0.05
Nodes (42): doses_left, missed_doses, still_taking, as_of, demo_decision, action, physician, expected (+34 more)

### Community 3 - "Red-Flag Screen & Test Fixtures"
Cohesion: 0.05
Nodes (32): screen(), make_patient(), store(), _submit(), test_drug_with_no_monitoring_rule_fails_closed(), test_expired_prescription_sends_not_received_to_physician(), test_low_egfr_holds_metformin(), test_medicine_outside_the_rule_set_blocks_one_click() (+24 more)

### Community 4 - "Scenario S3 Red Flag"
Cohesion: 0.05
Nodes (38): severity, started, still_taking, as_of, expected, red_flag, red_flag_rule, route (+30 more)

### Community 5 - "Store"
Cohesion: 0.25
Nodes (4): close_item(), record_decision(), _now(), Store

### Community 6 - "Scenario S4 Supply Problem"
Cohesion: 0.06
Nodes (35): days_without, as_of, expected, red_flag, route, id, labs, date (+27 more)

### Community 7 - "Bilingual Patient Messages"
Cohesion: 0.06
Nodes (34): ar, en, ar, en, ar, en, ar, en (+26 more)

### Community 8 - "create_app"
Cohesion: 0.24
Nodes (15): create_app(), bad_request(), chat_ctx(), close(), decide(), home(), inbox(), not_found() (+7 more)

### Community 9 - "Lab Definitions (LOINC)"
Cohesion: 0.04
Nodes (48): convert, loinc, name, unit, {INR}, [iU]/L, meq/L, mg/dL (+40 more)

### Community 10 - "MCP Server Tools"
Cohesion: 0.11
Nodes (10): close_item(), get_packet(), get_relevant_labs(), list_inbox(), list_medications(), reconcile_medications(), record_decision(), screen_red_flags() (+2 more)

### Community 11 - "Refill Checks Engine"
Cohesion: 0.21
Nodes (14): duplication_checks(), lab_checks(), prescription_check(), relevant_labs(), review_check(), run_refill_checks(), side_effect_checks(), _threshold_hit() (+6 more)

### Community 12 - "Data Models"
Cohesion: 0.18
Nodes (7): Patient, PatientRequest, RedFlagHit, build_packet(), issue_summary(), prescribing_problem(), route()

### Community 13 - "Physician Packet (spec)"
Cohesion: 0.17
Nodes (16): Automation Bias (rubber-stamping), Claude Desktop (dev + backup demo), create_packet(...), drs MCP Server (deterministic tools), Feature 2: Physician Packet (mock EHR inbox), FR-2.1 Ready-to-Decide Physician Packet, FR-2.3 Five Recommendation Types, FR-2.4 Physician Actions with Logging (+8 more)

### Community 14 - "Drug Rules & Replies (spec)"
Cohesion: 0.16
Nodes (17): ACE Inhibitor (lisinopril), Clinical Lead, draft_patient_reply(packet_id, lang), eGFR, Feature 3: Closing the Loop, FR-1.3 Structured Follow-up Question Bank, FR-3.1 Patient Reply After Physician Acts, FR-3.2 Templated Outcomes with LLM-Drafted Explanation (+9 more)

### Community 15 - "Interaction Rules"
Cohesion: 0.11
Nodes (17): duplication_groups, classes, effect, id, severity, signed_off, source, pairs (+9 more)

### Community 16 - "Monitoring Rules"
Cohesion: 0.11
Nodes (18): policy, dispense_gap_days, no_routine_labs, review_interval_days, rules, drug, drug_class, id (+10 more)

### Community 17 - "Pipeline & Recommendation"
Cohesion: 0.17
Nodes (8): submit_request(), _line(), recommend(), discrepancy_checks(), _item(), reconcile(), taking_drug_ids(), play_scenario()

### Community 18 - "Project Status & Delivery"
Cohesion: 0.22
Nodes (12): Dr S: Medication Refill & Reconciliation Co-pilot, graphify-out Knowledge Graph (GRAPH_REPORT.md), Judged Health-AI Competition, NFR-8 Demo Reliability, Recorded Backup Demo Video, Clinical Sign-off Tracker, Next Steps (ordered plan), O-1 Competition Details and Deadline (+4 more)

### Community 19 - "Patient Chat & Routing (spec)"
Cohesion: 0.19
Nodes (11): Feature 1: Patient Chat, FR-1.2 Four Request Types, FR-1.5 Arabic/English Text with RTL Layout, FR-1.6 Request Routing (supply vs physician), FR-1.9 Voice Input/Output (stretch), FR-2.7 Pharmacy/Supply Queue View, NFR-6 Localisation, route_request(request) (+3 more)

### Community 20 - "Reconciliation Drugs (spec)"
Cohesion: 0.22
Nodes (11): Statin (atorvastatin), FR-1.1 Medication Picker from Patient's Own List, INR, Curated Drug Interaction Table, LFTs (liver function tests), list_medications(patient_id), Pill Images / Generic Icons, S5 Reconciliation (warfarin + ibuprofen, stopped statin) (+3 more)

### Community 21 - "Red-Flag Rules"
Cohesion: 0.18
Nodes (10): rules, applies_to, id, label, message, patterns, signed_off, source (+2 more)

### Community 22 - "symptoms"
Cohesion: 0.08
Nodes (25): ar, en, ar, en, ar, en, ar, en (+17 more)

### Community 23 - "Red-Flag Safety (spec)"
Cohesion: 0.31
Nodes (7): 997 Ambulance Number, FR-1.4 Red-Flag Screen First on Every Message, FR-1.8 General Questions from Approved Content Only, FR-2.6 Urgent Alerts at Top of Inbox, S3 Red Flag: Lip Swelling on Lisinopril, screen_red_flags(patient_id, med_id, answers), O-4 Final Thresholds, Red-Flag List and Emergency Number

### Community 24 - "Trusted AI & Evidence"
Cohesion: 0.24
Nodes (7): Eval Set (30-50 patient messages, evals/), NFR-2 Human in the Loop, Ong 2025 (co-pilot evidence), SFDA (Saudi Food & Drug Authority), Trusted AI and Safety (judging criterion), O-5 Full Citation for Ong 2025, R-3 Safety Claims Without Evidence

### Community 25 - "Side-Effect Rules"
Cohesion: 0.20
Nodes (9): rules, action, drug, drug_class, id, note, patterns, signed_off (+1 more)

### Community 26 - "fhir_import.py"
Cohesion: 0.10
Nodes (20): _aliases(), bundle_patient(), _day(), _first(), import_paths(), _ingredient(), _labs(), map_product() (+12 more)

### Community 27 - "Pitch: why a hospital needs Dr S"
Cohesion: 0.22
Nodes (8): Demo order (about 5 minutes), Never say, Objections and answers, Pitch: why a hospital needs Dr S, Start with their pain, in their numbers, The ask: a pilot that can't hurt anyone, The one-liner for a hospital, Who's in the room, and what each person needs to hear

### Community 28 - "Synthetic Data & Privacy"
Cohesion: 0.33
Nodes (8): Data Layer, Hand-Authored Demo Scenarios (scenarios/), NFR-5 Privacy (synthetic data only), NFR-7 Reproducibility (fixed Synthea seed), PDPL (Saudi Personal Data Protection Law), Synthea (MITRE synthetic patient generator), .gitignore (secrets, generated data, graphify cache), R-2 Synthea Is US-Centric

### Community 29 - "cli.py"
Cohesion: 0.17
Nodes (8): _demo(), _eval(), _import(), main(), _show(), _try(), render(), inbox()

### Community 30 - "Eval Template"
Cohesion: 0.33
Nodes (5): messages, drugs, id, message, red_flag

### Community 31 - "Reconciliation & Readmissions"
Cohesion: 0.33
Nodes (4): Adverse Drug Events, FR-1.7 Reconciliation Questions, Avoidable Readmissions (impact story), reconcile_medications(patient_id, reported)

### Community 32 - "Drug Catalogue"
Cohesion: 0.50
Nodes (4): insulin_glargine, class, name_ar, name_en

### Community 33 - "Ibuprofen Entry"
Cohesion: 0.33
Nodes (6): ibuprofen, brands, class, name_ar, name_en, otc

### Community 34 - "Paracetamol Entry"
Cohesion: 0.29
Nodes (7): paracetamol, brands, class, match, name_ar, name_en, otc

### Community 35 - "Repo & Team Setup"
Cohesion: 0.40
Nodes (4): Engineering Lead, Private GitHub Repo dr-s, O-2 Stack and LLM Provider, O-6 Clinical Lead's GitHub Username

### Community 36 - "Amlodipine Entry"
Cohesion: 0.40
Nodes (5): brands, class, name_ar, name_en, amlodipine

### Community 37 - "Atorvastatin Entry"
Cohesion: 0.40
Nodes (5): brands, class, name_ar, name_en, atorvastatin

### Community 38 - "Lisinopril Entry"
Cohesion: 0.40
Nodes (5): lisinopril, brands, class, name_ar, name_en

### Community 39 - "Metformin Entry"
Cohesion: 0.40
Nodes (5): metformin, brands, class, name_ar, name_en

### Community 40 - "EHR Integration Path"
Cohesion: 0.83
Nodes (3): Epic In Basket, FHIR R4, SMART on FHIR

### Community 41 - "Gliclazide Entry"
Cohesion: 0.50
Nodes (4): gliclazide, class, name_ar, name_en

### Community 42 - "Losartan Entry"
Cohesion: 0.50
Nodes (4): losartan, class, name_ar, name_en

### Community 43 - "Potassium Chloride Entry"
Cohesion: 0.50
Nodes (4): potassium_chloride, class, name_ar, name_en

### Community 44 - "Ramipril Entry"
Cohesion: 0.50
Nodes (4): ramipril, class, name_ar, name_en

### Community 45 - "Spironolactone Entry"
Cohesion: 0.50
Nodes (4): spironolactone, class, name_ar, name_en

### Community 46 - "Warfarin Entry"
Cohesion: 0.33
Nodes (5): drugs, warfarin, class, name_ar, name_en

### Community 48 - "IP notes: can we stop a hospital copying this?"
Cohesion: 0.25
Nodes (7): IP notes: can we stop a hospital copying this?, Short answer, Sources, The timing trap, What actually protects you (do these this week), What Saudi patent law excludes (SAIP), Who to talk to

### Community 49 - "Agent guide: dr-s"
Cohesion: 0.33
Nodes (5): Agent guide: dr-s, Commands, Layout, Read order, Rules

### Community 50 - "insulin_human"
Cohesion: 0.33
Nodes (6): insulin_human, brands, class, match, name_ar, name_en

### Community 51 - "naproxen"
Cohesion: 0.33
Nodes (6): naproxen, brands, class, name_ar, name_en, otc

### Community 52 - "insulin_lispro"
Cohesion: 0.40
Nodes (5): insulin_lispro, brands, class, name_ar, name_en

### Community 53 - "rosuvastatin"
Cohesion: 0.40
Nodes (5): rosuvastatin, brands, class, name_ar, name_en

### Community 54 - "telmisartan"
Cohesion: 0.40
Nodes (5): telmisartan, brands, class, name_ar, name_en

### Community 55 - "valsartan"
Cohesion: 0.40
Nodes (5): valsartan, brands, class, name_ar, name_en

### Community 56 - "benazepril"
Cohesion: 0.50
Nodes (4): class, name_ar, name_en, benazepril

### Community 57 - "enalapril"
Cohesion: 0.50
Nodes (4): enalapril, class, name_ar, name_en

### Community 58 - "irbesartan"
Cohesion: 0.50
Nodes (4): irbesartan, class, name_ar, name_en

### Community 59 - "lovastatin"
Cohesion: 0.50
Nodes (4): lovastatin, class, name_ar, name_en

### Community 60 - "pravastatin"
Cohesion: 0.50
Nodes (4): pravastatin, class, name_ar, name_en

### Community 61 - "quinapril"
Cohesion: 0.50
Nodes (4): quinapril, class, name_ar, name_en

### Community 62 - "simvastatin"
Cohesion: 0.50
Nodes (4): simvastatin, class, name_ar, name_en

### Community 64 - "data.py"
Cohesion: 0.24
Nodes (12): _d(), get_patient(), imported(), _med(), _patient(), patients(), scenario_request(), scenarios() (+4 more)

### Community 65 - "options"
Cohesion: 0.15
Nodes (13): ar, en, ar, en, ar, en, longer, mild (+5 more)

### Community 66 - "options"
Cohesion: 0.18
Nodes (11): ar, en, routes_to, options, ar, en, no_prescription, not_sure (+3 more)

### Community 67 - "questions"
Cohesion: 0.29
Nodes (8): questions, question, ran_out, ar, en, id, type, ran_out

### Community 68 - "patient_chat.yaml"
Cohesion: 0.33
Nodes (5): ar, en, request_types, question, signed_off

### Community 69 - "rules.py"
Cohesion: 0.08
Nodes (26): Drug, _reply(), answer_routes_to_physician(), _check_action(), drugs(), interactions(), lab_name(), labs_meta() (+18 more)

### Community 70 - "side_effect"
Cohesion: 0.40
Nodes (6): side_effect, side_effect, ar, en, id, type

### Community 71 - "ui"
Cohesion: 0.50
Nodes (4): ar, en, ui, my_messages

### Community 72 - "app.py"
Cohesion: 0.12
Nodes (4): _answers(), _follow_up(), main(), _packet_order()

### Community 73 - "answer_yes"
Cohesion: 0.67
Nodes (3): ar, en, answer_yes

### Community 74 - "ask_about"
Cohesion: 0.67
Nodes (3): ar, en, ask_about

### Community 75 - "back"
Cohesion: 0.67
Nodes (3): ar, en, back

### Community 76 - "call_997"
Cohesion: 0.67
Nodes (3): ar, en, call_997

### Community 78 - "my_medicines"
Cohesion: 0.67
Nodes (3): ar, en, my_medicines

### Community 79 - "no_messages"
Cohesion: 0.67
Nodes (3): ar, en, no_messages

### Community 80 - "not_covered"
Cohesion: 0.67
Nodes (3): ar, en, not_covered

### Community 81 - "not_taking"
Cohesion: 0.67
Nodes (3): ar, en, not_taking

### Community 82 - "test_interactions.py"
Cohesion: 0.24
Nodes (7): interaction_checks(), _example(), test_ace_inhibitor_plus_arb_is_dual_raas_blockade(), test_every_interaction_detected_both_directions(), test_no_interaction_is_reported_honestly(), test_same_class_twice_is_a_duplicate(), test_warfarin_plus_ibuprofen_is_critical()

### Community 84 - "other_meds"
Cohesion: 0.67
Nodes (3): ar, en, other_meds

### Community 85 - "reference"
Cohesion: 0.67
Nodes (3): ar, en, reference

### Community 86 - "send"
Cohesion: 0.67
Nodes (3): ar, en, send

### Community 87 - "symptoms_now"
Cohesion: 0.67
Nodes (3): ar, en, symptoms_now

### Community 88 - "test_web.py"
Cohesion: 0.20
Nodes (8): client(), test_arabic_refill_reaches_the_physician_and_the_reply_comes_back_in_arabic(), test_critical_packet_refuses_approval_without_acknowledgement(), test_hosted_copy_needs_the_shared_password(), test_reconciliation_answers_reach_the_packet(), test_reset_keeps_the_old_state(), test_supply_problem_goes_to_pharmacy_unless_there_is_no_prescription(), test_tapped_symptom_is_an_emergency_without_any_text()

### Community 89 - "what_help"
Cohesion: 0.67
Nodes (3): what_help, ar, en

### Community 90 - "services"
Cohesion: 0.15
Nodes (12): key, sync, services, autoDeploy, branch, envVars, healthCheckPath, name (+4 more)

### Community 91 - "not_received"
Cohesion: 0.40
Nodes (6): ar, en, id, type, not_received, not_received

### Community 92 - "answer_no"
Cohesion: 0.67
Nodes (3): ar, en, answer_no

### Community 93 - "change_type"
Cohesion: 0.67
Nodes (3): ar, en, change_type

### Community 94 - "this_week"
Cohesion: 0.67
Nodes (3): this_week, ar, en

### Community 95 - "today"
Cohesion: 0.67
Nodes (3): today, ar, en

### Community 96 - "tell_more"
Cohesion: 0.67
Nodes (3): ar, en, tell_more

## Knowledge Gaps
- **10 isolated node(s):** `drs`, `NFR-3 Explainability`, `O-7 Physician Packet Language`, `K+ / Creatinine`, `FR-1.2 Four Request Types` (+5 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 627 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **4 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Store` connect `Store` to `Red-Flag Screen & Test Fixtures`, `app.py`, `create_app`, `MCP Server Tools`, `store.py`, `Pipeline & Recommendation`, `test_web.py`, `cli.py`?**
  _High betweenness centrality (0.011) - this node is a cross-community bridge._
- **Are the 12 inferred relationships involving `Patient` (e.g. with `lab_checks()` and `prescription_check()`) actually correct?**
  _`Patient` has 12 INFERRED edges - model-reasoned connections that need verification._
- **What connects `drs`, `NFR-3 Explainability`, `O-7 Physician Packet Language` to the rest of the system?**
  _10 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Scenario S5 Reconciliation` be split into smaller, more focused modules?**
  _Cohesion score 0.0425531914893617 - nodes in this community are weakly interconnected._
- **Why does `drugs` connect `Warfarin Entry` to `Drug Catalogue`, `Ibuprofen Entry`, `Paracetamol Entry`, `Amlodipine Entry`, `Atorvastatin Entry`, `Lisinopril Entry`, `Metformin Entry`, `Gliclazide Entry`, `Losartan Entry`, `Potassium Chloride Entry`, `Ramipril Entry`, `Spironolactone Entry`, `insulin_human`, `naproxen`, `insulin_lispro`, `rosuvastatin`, `telmisartan`, `valsartan`, `benazepril`, `enalapril`, `irbesartan`, `lovastatin`, `pravastatin`, `quinapril`, `simvastatin`?**
  _High betweenness centrality (0.011) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `Store` (e.g. with `close_item()` and `inbox()`) actually correct?**
  _`Store` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `Scenario S1 Happy Path` be split into smaller, more focused modules?**
  _Cohesion score 0.046511627906976744 - nodes in this community are weakly interconnected._