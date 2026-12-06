# Graph Report - dr-s  (2026-12-06)

## Corpus Check
- 43 files · ~17,022 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 751 nodes · 1214 edges · 48 communities (45 shown, 3 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 130 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Scenario S5 Reconciliation
- Scenario S1 Happy Path
- Scenario S2 Labs Overdue
- Red-Flag Screen & Test Fixtures
- Scenario S3 Red Flag
- CLI Demo & Eval
- Scenario S4 Supply Problem
- Bilingual Patient Messages
- Rule Loading & Patient Replies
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
- Interaction Tests
- Red-Flag Safety (spec)
- Trusted AI & Evidence
- Side-Effect Rules
- Scenario Data Loader
- MCP Tool Tests
- Synthetic Data & Privacy
- Rule Integrity Tests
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

## God Nodes (most connected - your core abstractions)
1. `Patient` - 30 edges
2. `submit_request()` - 21 edges
3. `Store` - 21 edges
4. `Medication` - 20 edges
5. `drug()` - 20 edges
6. `drs MCP Server (deterministic tools)` - 19 edges
7. `PatientRequest` - 19 edges
8. `Check` - 16 edges
9. `screen()` - 16 edges
10. `make_patient()` - 16 edges

## Surprising Connections (you probably didn't know these)
- `test_ace_inhibitor_plus_arb_is_dual_raas_blockade()` --calls--> `duplication_checks()`  [EXTRACTED]
  tests/safety/test_interactions.py → src/drs/checks.py
- `test_same_class_twice_is_a_duplicate()` --calls--> `duplication_checks()`  [EXTRACTED]
  tests/safety/test_interactions.py → src/drs/checks.py
- `make_patient()` --uses--> `Medication`  [INFERRED]
  tests/conftest.py → src/drs/models.py
- `make_patient()` --uses--> `Lab`  [INFERRED]
  tests/conftest.py → src/drs/models.py
- `test_expired_prescription_sends_not_received_to_physician()` --uses--> `Lab`  [INFERRED]
  tests/safety/test_missing_data.py → src/drs/models.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **drs MCP Server Deterministic Tool Suite** — readme_drs_mcp_server, readme_list_medications, readme_screen_red_flags, readme_get_relevant_labs, readme_run_refill_checks, readme_reconcile_medications, readme_route_request, readme_create_packet, readme_record_decision, readme_draft_patient_reply [EXTRACTED 1.00]
- **Proposed Demo Drug Set (O-3)** — status_o_3, readme_ace_inhibitor, readme_metformin, readme_atorvastatin, readme_warfarin, readme_insulin_sulfonylurea [EXTRACTED 1.00]
- **Safety and Human-in-the-Loop Guardrails** — readme_ai_recommends_physician_decides, readme_nfr_1, readme_nfr_2, readme_fr_2_2, readme_fr_2_5, readme_llm_role_boundaries, status_d_1, status_d_5 [INFERRED 0.85]

## Communities (48 total, 3 thin omitted)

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
Cohesion: 0.10
Nodes (24): screen(), make_patient(), store(), _submit(), test_expired_prescription_sends_not_received_to_physician(), test_low_egfr_holds_metformin(), test_missing_lab_blocks_one_click_and_orders_labs(), test_unknown_drug_fails_loudly() (+16 more)

### Community 4 - "Scenario S3 Red Flag"
Cohesion: 0.05
Nodes (38): severity, started, still_taking, as_of, expected, red_flag, red_flag_rule, route (+30 more)

### Community 5 - "CLI Demo & Eval"
Cohesion: 0.10
Nodes (9): _demo(), main(), get_packet(), render(), var_dir(), inbox(), record_decision(), _now() (+1 more)

### Community 6 - "Scenario S4 Supply Problem"
Cohesion: 0.06
Nodes (35): days_without, as_of, expected, red_flag, route, id, labs, date (+27 more)

### Community 7 - "Bilingual Patient Messages"
Cohesion: 0.06
Nodes (34): ar, en, ar, en, ar, en, ar, en (+26 more)

### Community 8 - "Rule Loading & Patient Replies"
Cohesion: 0.13
Nodes (21): Drug, _reply(), _check_action(), drugs(), interactions(), lab_name(), labs_meta(), _load() (+13 more)

### Community 9 - "Lab Definitions (LOINC)"
Cohesion: 0.07
Nodes (29): loinc, name, unit, loinc, name, unit, loinc, name (+21 more)

### Community 10 - "MCP Server Tools"
Cohesion: 0.12
Nodes (9): get_relevant_labs(), list_inbox(), list_medications(), list_patients(), reconcile_medications(), record_decision(), screen_red_flags(), submit_request() (+1 more)

### Community 11 - "Refill Checks Engine"
Cohesion: 0.18
Nodes (14): duplication_checks(), lab_checks(), prescription_check(), relevant_labs(), review_check(), run_refill_checks(), side_effect_checks(), _threshold_hit() (+6 more)

### Community 12 - "Data Models"
Cohesion: 0.18
Nodes (6): Patient, RedFlagHit, build_packet(), issue_summary(), prescribing_problem(), route()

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
Nodes (17): policy, dispense_gap_days, review_interval_days, rules, drug, drug_class, id, max_age_days (+9 more)

### Community 17 - "Pipeline & Recommendation"
Cohesion: 0.18
Nodes (7): submit_request(), _line(), recommend(), discrepancy_checks(), _item(), reconcile(), taking_drug_ids()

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

### Community 22 - "Interaction Tests"
Cohesion: 0.24
Nodes (7): interaction_checks(), _example(), test_ace_inhibitor_plus_arb_is_dual_raas_blockade(), test_every_interaction_detected_both_directions(), test_no_interaction_is_reported_honestly(), test_same_class_twice_is_a_duplicate(), test_warfarin_plus_ibuprofen_is_critical()

### Community 23 - "Red-Flag Safety (spec)"
Cohesion: 0.31
Nodes (7): 997 Ambulance Number, FR-1.4 Red-Flag Screen First on Every Message, FR-1.8 General Questions from Approved Content Only, FR-2.6 Urgent Alerts at Top of Inbox, S3 Red Flag: Lip Swelling on Lisinopril, screen_red_flags(patient_id, med_id, answers), O-4 Final Thresholds, Red-Flag List and Emergency Number

### Community 24 - "Trusted AI & Evidence"
Cohesion: 0.24
Nodes (7): Eval Set (30-50 patient messages, evals/), NFR-2 Human in the Loop, Ong 2025 (co-pilot evidence), SFDA (Saudi Food & Drug Authority), Trusted AI and Safety (judging criterion), O-5 Full Citation for Ong 2025, R-3 Safety Claims Without Evidence

### Community 25 - "Side-Effect Rules"
Cohesion: 0.20
Nodes (9): rules, action, drug, drug_class, id, note, patterns, signed_off (+1 more)

### Community 26 - "Scenario Data Loader"
Cohesion: 0.36
Nodes (7): get_patient(), _patient(), patients(), scenario_request(), scenarios(), Lab, PatientRequest

### Community 28 - "Synthetic Data & Privacy"
Cohesion: 0.33
Nodes (8): Data Layer, Hand-Authored Demo Scenarios (scenarios/), NFR-5 Privacy (synthetic data only), NFR-7 Reproducibility (fixed Synthea seed), PDPL (Saudi Personal Data Protection Law), Synthea (MITRE synthetic patient generator), .gitignore (secrets, generated data, graphify cache), R-2 Synthea Is US-Centric

### Community 30 - "Eval Template"
Cohesion: 0.33
Nodes (5): messages, drugs, id, message, red_flag

### Community 31 - "Reconciliation & Readmissions"
Cohesion: 0.33
Nodes (4): Adverse Drug Events, FR-1.7 Reconciliation Questions, Avoidable Readmissions (impact story), reconcile_medications(patient_id, reported)

### Community 32 - "Drug Catalogue"
Cohesion: 0.33
Nodes (5): drugs, insulin_glargine, class, name_ar, name_en

### Community 33 - "Ibuprofen Entry"
Cohesion: 0.33
Nodes (6): ibuprofen, brands, class, name_ar, name_en, otc

### Community 34 - "Paracetamol Entry"
Cohesion: 0.33
Nodes (6): paracetamol, brands, class, name_ar, name_en, otc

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
Cohesion: 0.50
Nodes (4): warfarin, class, name_ar, name_en

## Knowledge Gaps
- **10 isolated node(s):** `NFR-3 Explainability`, `O-7 Physician Packet Language`, `K+ / Creatinine`, `FR-1.2 Four Request Types`, `INR` (+5 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 403 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **3 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Store` connect `CLI Demo & Eval` to `Pipeline & Recommendation`, `MCP Server Tools`, `Red-Flag Screen & Test Fixtures`?**
  _High betweenness centrality (0.009) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `Patient` (e.g. with `lab_checks()` and `prescription_check()`) actually correct?**
  _`Patient` has 15 INFERRED edges - model-reasoned connections that need verification._
- **What connects `NFR-3 Explainability`, `O-7 Physician Packet Language`, `K+ / Creatinine` to the rest of the system?**
  _10 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Scenario S5 Reconciliation` be split into smaller, more focused modules?**
  _Cohesion score 0.0425531914893617 - nodes in this community are weakly interconnected._
- **Why does `drs MCP Server (deterministic tools)` connect `Physician Packet (spec)` to `Repo & Team Setup`, `Drug Rules & Replies (spec)`, `Patient Chat & Routing (spec)`, `Reconciliation Drugs (spec)`, `Red-Flag Safety (spec)`, `Synthetic Data & Privacy`, `Reconciliation & Readmissions`?**
  _High betweenness centrality (0.007) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `submit_request()` (e.g. with `Patient` and `PatientRequest`) actually correct?**
  _`submit_request()` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `Scenario S1 Happy Path` be split into smaller, more focused modules?**
  _Cohesion score 0.046511627906976744 - nodes in this community are weakly interconnected._