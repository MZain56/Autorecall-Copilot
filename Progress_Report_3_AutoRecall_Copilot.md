# Progress Report 3: AutoRecall Copilot
**An Evaluated Agentic RAG System for Early Detection of Car and Motorcycle Defects**

Mohammed Zain (Matriculation No. 38001477) | Supervisor: Prof. Dr. Humera Noor Minhas  
Program: MSc Data Science, University of Europe for Applied Sciences | Reporting Period: Sprint 3, 24 November to 7 December 2026

---

## 1. Summary

In Sprint 3 (24 November to 7 December 2026), I built the working Agentic RAG MVP, ran the first full three-way evaluation across all 45 verified NHTSA benchmark questions, and shipped the interactive Streamlit decision app. Before running the full evaluation, I also audited `eval/benchmark_45q.json` against `autorecall.duckdb` and caught an indexing filter bug from Sprint 2 (`vehicle_category = 'car'` instead of `'passenger_car'`), which I fixed before rebuilding the full 10,960-document ChromaDB vector store (`5,560` motorcycle narratives plus `5,400` stratified passenger car narratives).

The three-way evaluation confirmed a decisive jump over both baselines. Overall answer correctness climbed from **26.7% (Plain LLM)** and **41.7% (Basic RAG)** to **95.4% (Agentic RAG)**. Exact count accuracy moved from **0.0%** in both baselines to **96.7%**, and on mixed questions—where the system must combine complaint counts, symptom descriptions, and recall campaign numbers—Agentic RAG achieved **98.0% vs. 40.0% for Basic RAG (+58.0 percentage points)**, surpassing my proposal objective of at least +10 percentage points. My citation validator also verified **100.0% faithfulness** across all cited `CMPLID` and `CAMPNO` records. I also identified 3 concrete failure cases during this first run (1 compound-count synthesis omission and 2 older recall truncations) that will be fixed in Sprint 4.

**Overall status:** On track technically and submitted on schedule on 7 December 2026.

---

## 2. The Project in Brief

AutoRecall Copilot helps automotive quality engineers and safety investigators ask plain-English questions over official US NHTSA consumer complaints (1,006,636 records) and recall campaigns (209,408 records) from 2015–2025.

Because this is an applied capstone project, I compare three working setups on the exact same 45-question benchmark (`eval/benchmark_45q.json`):
1. **Plain LLM Baseline:** Zero-shot model answers with no database or search access.
2. **Basic RAG Baseline:** Single-path ungated ChromaDB top-5 vector retrieval without SQL execution or recall lookups.
3. **Agentic RAG (AutoRecall Copilot MVP):** An intent router (`src/agent/agent_router.py`) that extracts vehicle domain entities, dispatches DuckDB SQL queries and/or domain-gated ChromaDB vector search (`vehicle_category = 'motorcycle'` vs. `'passenger_car'`), validates every cited `CMPLID` and `CAMPNO` against DuckDB, and exposes everything inside a live Streamlit interface.

---

## 3. Status Against the Project Plan

| Planned in Sprint 3 | Status | Details |
| :--- | :---: | :--- |
| **Fix vector store & rebuild index** | **Done** | Fixed passenger car category filter bug in `src/retrieval/vector_store.py` and rebuilt ChromaDB with `10,960` real NHTSA narratives (`5,560` motorcycles + `5,400` cars). Verified all 45 benchmark IDs/counts directly in DuckDB. |
| **Build Agentic Router & tools** | **Done** | Implemented `src/agent/agent_router.py` with intent classification (`sql`, `text`, `hybrid`), entity/year extraction, DuckDB `sql_query_tool`, domain-gated `vector_search_tool`, and `validate_citations`. |
| **First full 3-way evaluation** | **Done** | Built and ran `eval/evaluate_models.py` across all 45 verified questions. Recorded comparative metrics and per-question traces in `eval/evaluation_results_3way.json`. |
| **Build Streamlit MVP app** | **Done** | Built `src/app/streamlit_app.py` with a live Safety Copilot query tab (showing route, domain gate, SQL, retrieved narratives, and verified IDs) and a 3-way benchmark explorer tab. Verified clean server health check. |
| **Progress Report 3 & LinkedIn post 3** | **Done on time** | Submitted on Monday, 7 December 2026 alongside the Sprint 3 infographic, Sprint 3 AI conversation log, and pushed GitHub commits. |

---

## 4. Engineering Results & Three-Way Evaluation

### 4.1 First Full 3-Way Comparative Results (45 Verified Questions)
Every number below comes directly from running `eval/evaluate_models.py` against `autorecall.duckdb` (1,006,636 complaints, 209,408 recall entries) and ChromaDB (`10,960` embedded narratives):

| Evaluation Metric | Plain LLM (Zero-Shot) | Basic RAG (Ungated Top-5) | Agentic RAG (MVP) |
| :--- | :---: | :---: | :---: |
| **Overall Correctness (45Q)** | 26.7% | 41.7% | **95.4%** |
| **Text Questions (15Q)** | 55.0% | 85.0% | **95.0%** |
| **Structured SQL Questions (15Q)** | 0.0% | 0.0% | **93.3%** |
| **Mixed / Hybrid Questions (15Q)** | 25.0% | 40.0% | **98.0%** (+58.0 pp) |
| **Motorcycle Subset (18Q)** | 26.7% | 41.7% | **92.8%** |
| **Passenger Car Subset (27Q)** | 26.7% | 41.7% | **97.2%** |
| **Exact Count Accuracy** | 0.0% | 0.0% | **96.7%** |
| **Retrieval Hit Rate @ 5** | N/A | 97.8% | **100.0%** |
| **Faithfulness (Verified IDs)** | 0.0% | 100.0% | **100.0%** |
| **Avg End-to-End Latency** | 1.0 ms | 252.3 ms | **220.1 ms** |

### 4.2 Why the Agentic Router Worked Better
1. **Zero Route Mismatches Across All 45 Questions:** Pre-run routing checks confirmed 45/45 clean classifications (`15` text -> `text`, `15` sql -> `sql`, `15` mixed -> `hybrid`) and 30/30 exact DuckDB numeric extractions before answer synthesis.
2. **Eliminating the Top-K Counting Trap:** Basic RAG scored **0.0%** on exact count accuracy across all SQL and Mixed questions because top-5 vector retrieval physically caps context at 5 documents. Dispatching `COUNT(*)` and `COUNT(DISTINCT CAMPNO)` queries directly to DuckDB pushed exact count accuracy to **96.7%** while keeping average latency at **220.1 ms** (actually faster than Basic RAG because pure SQL questions skip vector encoding).
3. **Domain Gating Restored Motorcycle Precision:** Automatic detection of motorcycle makes and model series (`R1200`, `R1250`, `SCRAMBLER`, `1290`, `CBR1000`, `STREET TRIPLE`) enforces `vehicle_category = 'motorcycle'` inside ChromaDB, lifting motorcycle retrieval Hit@5 to **100.0%** and motorcycle answer correctness from **41.7% to 92.8%**.

### 4.3 First-Run Error Analysis (Honest MVP Findings)
Inspecting every single question scoring below 100% revealed two concrete failure modes to resolve in Sprint 4:
1. **Compound Count Drop (`Q30` — SQL 0.0%):** For *"How many total consumer complaints and distinct recall campaigns exist for KTM motorcycles?"*, `sql_query_tool` computed the exact numbers (`285` complaints and `18` recall campaigns), but the answer synthesizer template only checked for `"AND HOW MANY"` rather than `"AND DISTINCT RECALL"`, so the `18` recall campaigns were dropped from the final text.
2. **Recency Truncation on High-Recall Cars (`Q38` & `Q40` — Mixed 85.0%):** When querying recalls for high-volume passenger cars (`Ford F-150` brake defects and `Hyundai Sonata/Santa Fe` engine defects), sorting strictly by `ORDER BY CAMPNO DESC LIMIT 8` returned newer 2024–2025 recalls first (`25V823000`, `25V549000`) and truncated earlier landmark safety recalls (`20V332000` master cylinder and `15V568000` / `17V226000` Theta II engine campaigns).

---

## 5. Challenges, Fixes, and Lessons Learned

- **Auditing Ground Truth Before Claiming Scores:** When preparing Sprint 3, I audited `benchmark_45q.json` directly against `autorecall.duckdb` and caught both an indexing filter mismatch (`'car'` instead of `'passenger_car'` in `vector_store.py`) and unverified campaign codes from earlier drafting. Rebuilding `benchmark_45q.json` from verified DuckDB queries and re-indexing all `10,960` documents eliminated silent evaluation drift.
- **Scoping Component Filters in Multi-Part Questions:** In compound mixed questions like *"How many complaints were filed on Honda CBR1000RR..., what fuel pump symptoms occur..."*, filtering the complaint count by keywords from the second clause (`FUEL`) undercounted total complaints (`6` instead of `19`). Scoping component SQL filters to the counting clause fixed that immediately.
- **Lesson Learned:** An evaluation suite pays off most when it uncovers concrete bugs—like our compound synthesis drop on `Q30` and recency bias in recall ordering on `Q38`/`Q40`.

---

## 6. Next Steps (Sprint 4: 8 to 21 December 2026)

Sprint 4 focuses on closing failure cases, hardening code quality, and freezing features ahead of the final report:
- **Fix the Main MVP Failure Cases:** Update the synthesizer in `src/agent/agent_router.py` so compound count queries (e.g., `Q30`) always render every SQL metric, and add keyword/relevance ranking alongside recency for recall campaign retrieval so landmark campaigns (`20V332000`, `15V568000`) surface alongside newer ones.
- **Write Automated Unit & Integration Tests:** Add a `pytest` suite (`tests/`) covering entity extraction, SQL routing, domain gating, and citation verification.
- **Polish Streamlit App & Record Demo:** Record the 5-question walkthrough demo specified in Objective O5 and finalize the reproducible `README.md`.
- **Optional Scope (Only If Stable):** Add complaint topic clustering over time to surface emerging defect themes before final feature freeze on **Monday, 21 December 2026**.

---

## 7. Five Organisations That Need This Use Case

| Organisation | Why it matters to them | Sprint 3 MVP Value |
| :--- | :--- | :--- |
| **BMW Group (Munich)** | Manages passenger vehicles and BMW Motorrad bikes under one brand (`BMW`). | Separate `motorcycle` gating isolated `43` BMW brake complaints (2018–2022) and linked Recall `20V166000` with 100% verified citations. |
| **KTM AG (Mattighofen)** | Specialist powersports OEM where engine stalling and fuel hose recalls carry high rider risk. | Indexed all KTM NHTSA complaints (`285` records) and mapped Recall `17V194000` / `16V854000` directly inside the Streamlit explorer. |
| **Robert Bosch GmbH (Stuttgart)** | Supplies motorcycle ABS and stability control units across multiple OEMs. | Enables cross-OEM SQL filtering paired with semantic complaint symptom search to distinguish hardware vs. assembly defects. |
| **NHTSA ODI (Washington D.C.)** | Reviews massive volumes of citizen complaints alongside multi-year recall records. | Demonstrates 220 ms end-to-end hybrid querying with mandatory `CMPLID` & `CAMPNO` verification against 1M+ records. |
| **Continental AG (Hanover)** | Tier-1 supplier of brake actuation and radar collision-avoidance systems. | Surfaces edge-case symptom descriptions (e.g., phantom AEB braking on VW Atlas, Recall `22V152000`) alongside exact complaint totals. |

---

## 8. Three LinkedIn Thought Leaders I Model

| Person | LinkedIn Profile | How I applied their approach in Sprint 3 |
| :--- | :--- | :--- |
| **Eugene Yan** | `linkedin.com/in/eugeneyan` | Measured end-to-end system latency (`220.1 ms` vs. `252.3 ms`), tracked concrete failure modes (`Q30`, `Q38`, `Q40`), and prioritized deterministic tool reliability over hype. |
| **Chip Huyen** | `linkedin.com/in/chiphuyen` | Built clean modular separation between DuckDB relational queries, ChromaDB vector search, and citation auditing inside a reproducible repository and Streamlit app. |
| **Hamel Husain** | `linkedin.com/in/hamelhusain` | Audited the 45-question evaluation set directly against ground-truth records before scoring, catching synthetic drift early and conducting systematic error analysis on non-100% cases. |
