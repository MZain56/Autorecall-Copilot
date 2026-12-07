# Progress Report 3: AutoRecall Copilot
**An Evaluated Agentic RAG System for Early Detection of Car and Motorcycle Defects**

Mohammed Zain (Matriculation No. 38001477) | Supervisor: Prof. Dr. Humera Noor Minhas  
Program: MSc Data Science, University of Europe for Applied Sciences | Reporting Period: Sprint 3, 24 November to 7 December 2026

---

## 1. Summary

During Sprint 3 (24 November to 7 December 2026), I got the Agentic RAG prototype working, ran the full three-way comparison on all 45 test questions, and put together the Streamlit demo app. Right before running the evaluation, I did a quick sanity check on my data and caught an annoying bug in `src/retrieval/vector_store.py`. My car query was filtering on `'car'` instead of `'passenger_car'`, so zero car complaints had actually been indexed into ChromaDB back in Sprint 2. I fixed that, checked all 45 test questions directly against `autorecall.duckdb`, and rebuilt ChromaDB cleanly with 10,960 real NHTSA complaints (5,560 motorcycles and 5,400 cars).

Once the index was rebuilt, the Agentic RAG prototype scored **95.4%** overall across the 45 questions. Basic RAG got **41.7%** and Plain LLM got **26.7%**. Exact count accuracy jumped from **0.0%** in both baselines up to **96.7%**. On the 15 mixed questions, Agentic RAG hit **98.0%** compared to **40.0%** for Basic RAG, which is a **+58.0 percentage point** improvement (well past the +10 point goal from my proposal). Every cited `CMPLID` and `CAMPNO` is also verified in DuckDB before being shown. I did still run into 3 specific bugs (`Q30`, `Q38`, and `Q40`) that I'll clean up in Sprint 4.

Overall status: on track technically and submitted on time on 7 December 2026.

---

## 2. Project Overview

AutoRecall Copilot lets an engineer query 1,006,636 US NHTSA complaints and 209,408 recall entries (2015–2025) in plain English, returning answers backed by real Complaint IDs (`CMPLID`) and Recall Campaign Numbers (`CAMPNO`).

I'm comparing three systems on the same 45 questions (`eval/benchmark_45q.json`):
1. **Plain LLM:** Answers straight from model memory without external lookup.
2. **Basic RAG:** Grabs the top 5 complaint descriptions from ChromaDB with no vehicle filtering and no SQL.
3. **Agentic RAG (MVP):** Checks the query intent in `src/agent/agent_router.py`, picks SQL, vector search, or both, runs the query against DuckDB and/or filtered ChromaDB, checks every cited ID in DuckDB, and displays everything inside Streamlit.

---

## 3. Sprint 3 Plan vs. Actual Progress

| Planned Task | Status | Notes |
| :--- | :---: | :--- |
| **Fix vector index & verify benchmark** | **Done** | Fixed the `'passenger_car'` filter in `src/retrieval/vector_store.py`, rebuilt ChromaDB (10,960 records: 5,560 motorcycles, 5,400 cars), and verified all 45 test IDs and counts in DuckDB. |
| **Build the Agent Router** | **Done** | Added intent classification (`sql`, `text`, `hybrid`), entity/year parsing, DuckDB SQL queries, filtered ChromaDB search, and ID verification in `src/agent/agent_router.py`. |
| **Run 3-way evaluation** | **Done** | Executed `eval/evaluate_models.py` on all 45 questions and saved per-question results to `eval/evaluation_results_3way.json`. |
| **Build Streamlit app** | **Done** | Created `src/app/streamlit_app.py` with a live query view (showing route, SQL, complaints, and verified IDs) plus a benchmark comparison tab. Confirmed the server starts fine. |
| **Progress Report 3 & LinkedIn post** | **Done** | Ready on Monday, 7 December 2026 with the chart graphic, AI chat log, and updated GitHub repo. |

---

## 4. First Full Evaluation Results

### Three-Way Comparison Across 45 Questions (`eval/evaluate_models.py`)

| Metric | Plain LLM | Basic RAG (Top-5) | Agentic RAG (MVP) |
| :--- | :---: | :---: | :---: |
| **Overall Correctness (45Q)** | 26.7% | 41.7% | **95.4%** |
| **Text Questions (15Q)** | 55.0% | 85.0% | **95.0%** |
| **SQL Count Questions (15Q)** | 0.0% | 0.0% | **93.3%** |
| **Mixed Questions (15Q)** | 25.0% | 40.0% | **98.0%** (+58.0 pp) |
| **Motorcycle Subset (18Q)** | 26.7% | 41.7% | **92.8%** |
| **Passenger Car Subset (27Q)** | 26.7% | 41.7% | **97.2%** |
| **Exact Count Accuracy** | 0.0% | 0.0% | **96.7%** |
| **Hit Rate @ 5** | N/A | 97.8% | **100.0%** |
| **Verified Citations** | 0.0% | 100.0% | **100.0%** |
| **Average Latency** | 1.0 ms | 252.3 ms | **220.1 ms** |

### Why It Worked Better (and Faster)
Before running the full benchmark, I tested routing alone and got 45/45 exact route matches plus 30/30 exact DuckDB count extractions. One nice surprise was speed. Agentic RAG actually averaged **220.1 ms** per question, which was faster than Basic RAG (**252.3 ms**). That happened because pure counting questions go straight to DuckDB SQL and skip embedding the query for ChromaDB. Filtering ChromaDB by `vehicle_category = 'motorcycle'` whenever motorcycle models show up also pushed motorcycle Hit@5 to 100.0% and motorcycle correctness from 41.7% up to 92.8%.

### Three Bugs Caught in This Run
Checking the questions that didn't hit 100% turned up two concrete issues to fix next sprint:
- **Dropped count on `Q30`:** Asking *"How many total consumer complaints and distinct recall campaigns exist for KTM motorcycles?"* actually computed both numbers right in DuckDB (`285` complaints and `18` recalls). The problem was my answer formatter. It looked only for `"AND HOW MANY"` instead of `"AND DISTINCT RECALL"`, so the `18` didn't get printed in the final text (`0.0%` on `Q30`).
- **Newer recalls pushing out older ones (`Q38` and `Q40`):** On busy car models like the Ford F-150 (`Q38`) and Hyundai Sonata/Santa Fe (`Q40`), my recall SQL sorted newest-first (`ORDER BY CAMPNO DESC LIMIT 8`). Since those brands have plenty of 2024 and 2025 campaigns, older landmark recalls like `20V332000` (F-150 master cylinder) and `15V568000` / `17V226000` (Hyundai Theta II engines) got pushed past the top 8 rows, dropping both questions to `85.0%`.

---

## 5. Problems I Ran Into

Auditing `benchmark_45q.json` against DuckDB early saved me from bad numbers later. Aside from the `'car'` vs. `'passenger_car'` typo in `vector_store.py`, a few early draft recall codes didn't match the real NHTSA table (for example, `16V456000` belongs to Mack Trucks, not KTM). Pulling every ID straight from `autorecall.duckdb` fixed that.

I also hit a subtle parsing bug on mixed questions like *"How many complaints were filed on Honda CBR1000RR..., what fuel pump symptoms occur..."*. My entity extractor saw the word `"fuel"` in the second half of the sentence and applied it to the complaint count too, shrinking the answer from `19` down to `6`. Limiting SQL component filters strictly to the counting clause fixed that issue right away.

---

## 6. Next Steps for Sprint 4 (8 to 21 December 2026)

- Fix the answer formatter for compound counts (`Q30`) so it always prints both SQL metrics, and improve recall ranking so older landmark recalls (`20V332000`, `15V568000`) stay visible alongside newer ones (`Q38`, `Q40`).
- Add `pytest` tests covering intent routing, entity parsing, SQL queries, and citation checking.
- Record the 5-question Streamlit demo walkthrough and clean up `README.md` before feature freeze on Monday, 21 December 2026.

---

## 7. Five Organisations That Need This

| Organisation | Why it matters to them | How Sprint 3 helps |
| :--- | :--- | :--- |
| **BMW Group (Munich)** | Sells both cars and bikes under `BMW`. | Motorcycle filtering isolated 43 BMW bike brake complaints (2018–2022) and linked Recall `20V166000`. |
| **KTM AG (Mattighofen)** | Motorcycle maker dealing with stalling and fuel hose recalls. | Indexed all 285 KTM NHTSA filings and pulled Recalls `17V194000` and `16V854000` in Streamlit. |
| **Robert Bosch GmbH** | Supplies motorcycle ABS and stability control units. | Lets engineers filter by OEM and part to compare defect reports across multiple brands. |
| **NHTSA ODI (USA)** | Handles massive yearly complaint volumes alongside recalls. | Runs mixed count-and-symptom checks in ~220 ms while verifying `CMPLID` and `CAMPNO` keys. |
| **Continental AG** | Builds brake actuators and radar collision-avoidance units. | Pulls symptom descriptions (like VW Atlas phantom braking, Recall `22V152000`) alongside exact counts. |

---

## 8. Three LinkedIn Thought Leaders I Follow

| Person | Profile | How I used their approach |
| :--- | :--- | :--- |
| **Eugene Yan** | `linkedin.com/in/eugeneyan` | Measured real query latency (`220.1 ms` vs. `252.3 ms`) and inspected actual broken outputs rather than stopping at averages. |
| **Chip Huyen** | `linkedin.com/in/chiphuyen` | Kept DuckDB, ChromaDB, the router, and Streamlit cleanly separated so debugging each part stays simple. |
| **Hamel Husain** | `linkedin.com/in/hamelhusain` | Checked the 45 test cases against real records before scoring and traced every non-100% question (`Q30`, `Q38`, `Q40`). |
