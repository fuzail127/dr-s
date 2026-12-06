# Graph Report - dr-s  (2026-12-06)

## Corpus Check
- Corpus is ~4,940 words - fits in a single context window. You may not need a graph.

## Summary
- 120 nodes · 216 edges · 11 communities
- Extraction: 74% EXTRACTED · 26% INFERRED · 0% AMBIGUOUS · INFERRED: 56 edges (avg confidence: 0.89)
- Token cost: 14,000 input · 17,000 output

## Community Hubs (Navigation)
- Physician Packet & MCP Tools
- Drug Rules & Patient Replies
- Project Status & Delivery
- Patient Chat & Routing
- Reconciliation Drugs & Interactions
- Red-Flag Safety
- Trusted AI & Evidence
- Synthetic Data & Privacy
- Reconciliation & Readmissions
- Repo & Team Setup
- EHR Integration Path

## God Nodes (most connected - your core abstractions)
1. `drs MCP Server (deterministic tools)` - 19 edges
2. `Hand-Authored Demo Scenarios (scenarios/)` - 12 edges
3. `Feature 1: Patient Chat` - 11 edges
4. `Starting Clinical Rules (placeholders)` - 11 edges
5. `Feature 2: Physician Packet (mock EHR inbox)` - 10 edges
6. `STATUS.md: Project Status Source of Truth` - 10 edges
7. `Clinical Lead` - 9 edges
8. `FR-1.4 Red-Flag Screen First on Every Message` - 9 edges
9. `Next Steps (ordered plan)` - 8 edges
10. `Clinical Sign-off Tracker` - 7 edges

## Surprising Connections (you probably didn't know these)
- `D-1 AI Recommends, Physician Decides` --semantically_similar_to--> `Core Principle: AI Recommends, Physician Decides`  [INFERRED] [semantically similar]
  STATUS.md → README.md
- `O-6 Clinical Lead's GitHub Username` --references--> `Clinical Lead`  [EXTRACTED]
  STATUS.md → README.md
- `Clinical Sign-off Tracker` --conceptually_related_to--> `FR-1.4 Red-Flag Screen First on Every Message`  [INFERRED]
  STATUS.md → README.md
- `D-5 Red Flags Rule-Based First` --semantically_similar_to--> `NFR-1 Safety: Rule-Based Red Flags First`  [INFERRED] [semantically similar]
  STATUS.md → README.md
- `D-4 Synthetic Data Only` --semantically_similar_to--> `NFR-5 Privacy (synthetic data only)`  [INFERRED] [semantically similar]
  STATUS.md → README.md

## Hyperedges (group relationships)
- **drs MCP Server Deterministic Tool Suite** — readme_drs_mcp_server, readme_list_medications, readme_screen_red_flags, readme_get_relevant_labs, readme_run_refill_checks, readme_reconcile_medications, readme_route_request, readme_create_packet, readme_record_decision, readme_draft_patient_reply [EXTRACTED 1.00]
- **Safety and Human-in-the-Loop Guardrails** — readme_ai_recommends_physician_decides, readme_nfr_1, readme_nfr_2, readme_fr_2_2, readme_fr_2_5, readme_llm_role_boundaries, status_d_1, status_d_5 [INFERRED 0.85]
- **Proposed Demo Drug Set (O-3)** — status_o_3, readme_ace_inhibitor, readme_metformin, readme_atorvastatin, readme_warfarin, readme_insulin_sulfonylurea [EXTRACTED 1.00]

## Communities (11 total, 0 thin omitted)

### Community 0 - "Physician Packet & MCP Tools"
Cohesion: 0.17
Nodes (16): Automation Bias (rubber-stamping), Claude Desktop (dev + backup demo), create_packet(...), drs MCP Server (deterministic tools), Feature 2: Physician Packet (mock EHR inbox), FR-2.1 Ready-to-Decide Physician Packet, FR-2.3 Five Recommendation Types, FR-2.4 Physician Actions with Logging (+8 more)

### Community 1 - "Drug Rules & Patient Replies"
Cohesion: 0.16
Nodes (17): ACE Inhibitor (lisinopril), Clinical Lead, draft_patient_reply(packet_id, lang), eGFR, Feature 3: Closing the Loop, FR-1.3 Structured Follow-up Question Bank, FR-3.1 Patient Reply After Physician Acts, FR-3.2 Templated Outcomes with LLM-Drafted Explanation (+9 more)

### Community 2 - "Project Status & Delivery"
Cohesion: 0.22
Nodes (12): Dr S: Medication Refill & Reconciliation Co-pilot, graphify-out Knowledge Graph (GRAPH_REPORT.md), Judged Health-AI Competition, NFR-8 Demo Reliability, Recorded Backup Demo Video, Clinical Sign-off Tracker, Next Steps (ordered plan), O-1 Competition Details and Deadline (+4 more)

### Community 3 - "Patient Chat & Routing"
Cohesion: 0.19
Nodes (11): Feature 1: Patient Chat, FR-1.2 Four Request Types, FR-1.5 Arabic/English Text with RTL Layout, FR-1.6 Request Routing (supply vs physician), FR-1.9 Voice Input/Output (stretch), FR-2.7 Pharmacy/Supply Queue View, NFR-6 Localisation, route_request(request) (+3 more)

### Community 4 - "Reconciliation Drugs & Interactions"
Cohesion: 0.22
Nodes (11): Statin (atorvastatin), FR-1.1 Medication Picker from Patient's Own List, INR, Curated Drug Interaction Table, LFTs (liver function tests), list_medications(patient_id), Pill Images / Generic Icons, S5 Reconciliation (warfarin + ibuprofen, stopped statin) (+3 more)

### Community 5 - "Red-Flag Safety"
Cohesion: 0.31
Nodes (7): 997 Ambulance Number, FR-1.4 Red-Flag Screen First on Every Message, FR-1.8 General Questions from Approved Content Only, FR-2.6 Urgent Alerts at Top of Inbox, S3 Red Flag: Lip Swelling on Lisinopril, screen_red_flags(patient_id, med_id, answers), O-4 Final Thresholds, Red-Flag List and Emergency Number

### Community 6 - "Trusted AI & Evidence"
Cohesion: 0.24
Nodes (7): Eval Set (30-50 patient messages, evals/), NFR-2 Human in the Loop, Ong 2025 (co-pilot evidence), SFDA (Saudi Food & Drug Authority), Trusted AI and Safety (judging criterion), O-5 Full Citation for Ong 2025, R-3 Safety Claims Without Evidence

### Community 7 - "Synthetic Data & Privacy"
Cohesion: 0.33
Nodes (8): Data Layer, Hand-Authored Demo Scenarios (scenarios/), NFR-5 Privacy (synthetic data only), NFR-7 Reproducibility (fixed Synthea seed), PDPL (Saudi Personal Data Protection Law), Synthea (MITRE synthetic patient generator), .gitignore (secrets, generated data, graphify cache), R-2 Synthea Is US-Centric

### Community 8 - "Reconciliation & Readmissions"
Cohesion: 0.33
Nodes (4): Adverse Drug Events, FR-1.7 Reconciliation Questions, Avoidable Readmissions (impact story), reconcile_medications(patient_id, reported)

### Community 9 - "Repo & Team Setup"
Cohesion: 0.40
Nodes (4): Engineering Lead, Private GitHub Repo dr-s, O-2 Stack and LLM Provider, O-6 Clinical Lead's GitHub Username

### Community 10 - "EHR Integration Path"
Cohesion: 0.83
Nodes (3): Epic In Basket, FHIR R4, SMART on FHIR

## Knowledge Gaps
- **9 isolated node(s):** `SFDA (Saudi Food & Drug Authority)`, `FR-1.2 Four Request Types`, `NFR-2 Human in the Loop`, `NFR-3 Explainability`, `K+ / Creatinine` (+4 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 11 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `drs MCP Server (deterministic tools)` connect `Physician Packet & MCP Tools` to `Drug Rules & Patient Replies`, `Patient Chat & Routing`, `Reconciliation Drugs & Interactions`, `Red-Flag Safety`, `Synthetic Data & Privacy`, `Reconciliation & Readmissions`, `Repo & Team Setup`?**
  _High betweenness centrality (0.289) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `Starting Clinical Rules (placeholders)` (e.g. with `FR-2.3 Five Recommendation Types` and `rules/ Clinical Rules (YAML, clinical lead owns)`) actually correct?**
  _`Starting Clinical Rules (placeholders)` has 5 INFERRED edges - model-reasoned connections that need verification._
- **What connects `SFDA (Saudi Food & Drug Authority)`, `FR-1.2 Four Request Types`, `NFR-2 Human in the Loop` to the rest of the system?**
  _9 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Why does `Hand-Authored Demo Scenarios (scenarios/)` connect `Synthetic Data & Privacy` to `Drug Rules & Patient Replies`, `Project Status & Delivery`, `Patient Chat & Routing`, `Reconciliation Drugs & Interactions`, `Red-Flag Safety`, `Trusted AI & Evidence`?**
  _High betweenness centrality (0.170) - this node is a cross-community bridge._
- **Why does `Feature 1: Patient Chat` connect `Patient Chat & Routing` to `Physician Packet & MCP Tools`, `Drug Rules & Patient Replies`, `Reconciliation Drugs & Interactions`, `Red-Flag Safety`, `Reconciliation & Readmissions`?**
  _High betweenness centrality (0.157) - this node is a cross-community bridge._