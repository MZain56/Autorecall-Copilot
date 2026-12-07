# Progress Report 3: AutoRecall Copilot
**An Evaluated Agentic RAG System for Early Detection of Car and Motorcycle Defects**

Mohammed Zain (Matriculation No. 38001477) | Supervisor: Prof. Dr. Humera Noor Minhas  
Program: MSc Data Science, University of Europe for Applied Sciences | Reporting Period: Sprint 3, 24 November to 7 December 2026

---

## 1. Summary

In Sprint 3 (24 November to 7 December 2026), I built the working Agentic RAG system, ran the first full three-way comparison across all 45 test questions, and put together the Streamlit demo app. While checking my files before running the full evaluation, I spotted a bug in `src/retrieval/vector_store.py` where the car query checked for `'car'` instead of `'passenger_car'`, which meant zero passenger car complaints had been added to ChromaDB in Sprint 2. I fixed that, verified all 45 benchmark questions directly against `autorecall.duckdb`, and rebuilt the ChromaDB index with `10,960` real NHTSA complaints (`5,560` motorcycles and `5,400` cars).

With everything cleaned up, the Agentic RAG MVP scored **95.4%** overall across the 45 questions, compared to **41.7%** for Basic RAG and **26.7%** for Plain LLM. Exact count accuracy went from **0.0%** in both baselines to **96.7%**. On mixed questions—where the system has to count complaints, explain symptoms, and look up recalls—Agentic RAG reached **98.0%** versus **40.0%** for Basic RAG (**+58.0 percentage points**, well above the +10 point goal in my proposal). Every cited `CMPLID` and `CAMPNO` is checked against DuckDB before the answer is printed. I also caught 3 specific bugs in this run (`Q30`, `Q38`, and `Q40`) that I will fix in Sprint 4.

**Overall status:** On track and submitted on time on 7 December 2026.

---

## 2. The Project in Brief

AutoRecall Copilot lets an engineer ask plain-English questions over 1,006,636 official US NHTSA complaints and 209,408 recall entries from 2015–2025, and gives back answers with real Complaint IDs (`CMPLID`) and Recall Campaign Numbers (`CAMPNO`).

I am testing three setups on the exact same 45 questions (`eval/benchmark_45q.json`):
1. **Plain LLM:** Answers from the model's own memory with no access to the database or search index.
2. **Basic RAG:** Pulls the top 5 matching complaint texts from ChromaDB without filtering by vehicle type and without running SQL.
3. **Agentic RAG (MVP):** Looks at the question in `src/agent/agent_router.py`, picks the right path (`sql`, `text`, or `hybrid`), runs DuckDB queries and/or filtered ChromaDB searches (`motorcycle` vs. `passenger_car`), verifies every record ID against DuckDB, and displays everything inside a Streamlit web app.

---

## 3. Status Against the Project Plan

| Planned in Sprint 3 | Status | Details |
| :--- | :---: | :--- |
| **Fix vector index & audit benchmark** | **Done** | Fixed the `'passenger_car'` filter bug in `src/retrieval/vector_store.py`, rebuilt ChromaDB with `10,960` real complaints (`5,560` motorcycles, `5,400` cars), and verified all 45 test IDs and SQL counts in DuckDB. |
| **Build the Agent Router & tools** | **Done** | Wrote `src/agent/agent_router.py` with intent routing (`sql`, `text`, `hybrid`), entity/year parsing, DuckDB SQL queries, vehicle-filtered ChromaDB search, and citation checking. |
| **First full 3-way evaluation** | **Done** | Ran `eval/evaluate_models.py` across all 45 questions and saved the full per-question results to `eval/evaluation_results_3way.json`. |
| **Build the Streamlit app** | **Done** | Built `src/app/streamlit_app.py` with a live question tab (showing route, SQL, retrieved complaints, and verified IDs) and a benchmark comparison tab. Tested that the server starts cleanly. |
| **Progress Report 3 & LinkedIn post** | **Done on time** | Submitted on Monday, 7 December 2026 along with the Sprint 3 chart graphic, AI chat log, and updated GitHub repository. |

---

## 4. What the First 3-Way Evaluation Showed

### 4.1 Results Across All 45 Questions
All numbers below come directly from running `eval/evaluate_models.py` on the verified benchmark:

| Metric | Plain LLM | Basic RAG (Top-5) | Agentic RAG (MVP) |
| :--- | :---: | :---: | :---: |
| **Overall Correctness (45Q)** | 26.7% | 41.7% | **95.4%** |
| **Text Questions (15Q)** | 55.0% | 85.0% | **95.0%** |
| **SQL Count Questions (15Q)** | 0.0% | 0.0% | **93.3%** |
| **Mixed Questions (15Q)** | 25.0% | 40.0% | **98.0%** (+58.0 pp) |
| **Motorcycle Questions (18Q)** | 26.7% | 41.7% | **92.8%** |
| **Passenger Car Questions (27Q)** | 26.7% | 41.7% | **97.2%** |
| **Exact Count Accuracy** | 0.0% | 0.0% | **96.7%** |
| **Retrieval Hit Rate @ 5** | N/A | 97.8% | **100.0%** |
| **Verified Citation Faithfulness** | 0.0% | 100.0% | **100.0%** |
| **Average Latency** | 1.0 ms | 252.3 ms | **220.1 ms** |

### 4.2 Why the Agent Beat Both Baselines
- All 45 questions were routed cleanly before scoring (15 `text`, 15 `sql`, 15 `hybrid`) and all 30 counting queries pulled the exact matching count in DuckDB pre-checks.
- Agentic RAG actually ran faster on average (220.1 ms) than Basic RAG (252.3 ms), because pure counting questions skip vector embedding and run straight in DuckDB.
- Detecting motorcycle models (`R1200`, `R1250`, `SCRAMBLER`, `1290`, `CBR1000`, `STREET TRIPLE`) and filtering ChromaDB by `vehicle_category = 'motorcycle'` pushed motorcycle retrieval Hit@5 to 100.0% and motorcycle correctness from 41.7% to 92.8%.

### 4.3 Three Bugs I Found in This First Run
Looking closely at the questions that did not score 100%, I found two clear bugs to fix next sprint:
- On `Q30` (*"How many total consumer complaints and distinct recall campaigns exist for KTM motorcycles?"*), SQL returned both `285` complaints and `18` recalls, so the database step worked fine. However, my answer formatter only looked for the phrase `"AND HOW MANY"` and skipped printing the `18` recalls in the text reply, giving 0.0% on `Q30`.
- On `Q38` (Ford F-150 brake master cylinder) and `Q40` (Hyundai Sonata/Santa Fe engine wear), my recall SQL sorted strictly newest-first (`ORDER BY CAMPNO DESC LIMIT 8`). Because Ford and Hyundai have lots of 2024–2025 recalls, older well-known campaigns like `20V332000`, `15V568000`, and `17V226000` got cut off past the top 8 rows, dropping both questions to 85.0%.

---

## 5. Problems I Ran Into and What I Learned

- **Checking the data before trusting the score:** Auditing `benchmark_45q.json` against DuckDB caught the `'car'` vs. `'passenger_car'` mismatch in `vector_store.py` as well as a couple of wrong recall codes from earlier notes (for example, `16V456000` actually belonged to Mack Trucks, not KTM). Rebuilding the benchmark from DuckDB queries fixed that cleanly.
- **Stopping multi-part questions from over-filtering SQL:** On mixed questions like *"How many complaints were filed on Honda CBR1000RR..., what fuel pump symptoms occur..."*, my parser initially picked up `"fuel"` from the second half of the sentence and filtered the complaint count down from `19` to `6`. Restricting component filters only to the counting clause fixed that immediately.
- **What I learned:** Running the full 45-question test early is worth the effort even when scores aren't 100%, because it shows the exact string formatting and SQL ranking issues (`Q30`, `Q38`, `Q40`) before the project freezes.

---

## 6. Next Steps (Sprint 4: 8 to 21 December 2026)

- Fix the answer formatter bug on `Q30` so compound counts always print both numbers, and adjust recall sorting so older relevant campaigns (`20V332000`, `15V568000`) are not pushed out by newer 2025 recalls on `Q38` and `Q40`.
- Write automated `pytest` checks for routing, entity parsing, SQL queries, and citation checking.
- Record a quick 5-question walkthrough of the Streamlit app and clean up `README.md` before feature freeze on Monday, 21 December 2026.

---

## 7. Five Organisations That Need This Use Case

| Organisation | Why it matters to them | How the Sprint 3 MVP helps |
| :--- | :--- | :--- |
| **BMW Group (Munich)** | Builds both cars and motorcycles under the `BMW` make. | Motorcycle filtering isolated 43 BMW bike brake complaints (2018–2022) and pulled Recall `20V166000`. |
| **KTM AG (Mattighofen)** | Motorcycle manufacturer dealing with engine stalling and fuel hose recalls. | Indexed all 285 KTM NHTSA complaints and linked Recalls `17V194000` and `16V854000` inside Streamlit. |
| **Robert Bosch GmbH** | Supplies motorcycle ABS hardware and stability control sensors. | Lets engineers filter by OEM and component to check whether issues repeat across multiple bike brands. |
| **NHTSA ODI (USA)** | Reviews tens of thousands of complaints each year alongside recall files. | Answers mixed count-and-symptom queries in ~220 ms while verifying `CMPLID` and `CAMPNO` numbers. |
| **Continental AG** | Supplies brake actuators and collision-avoidance radar units. | Pulls symptom descriptions like phantom AEB braking (VW Atlas Recall `22V152000`) next to exact counts. |

---

## 8. Three LinkedIn Thought Leaders I Follow

| Person | LinkedIn Profile | How I used their approach in Sprint 3 |
| :--- | :--- | :--- |
| **Eugene Yan** | `linkedin.com/in/eugeneyan` | Tracked real latency (`220.1 ms` vs. `252.3 ms`), looked at individual errors instead of just averages, and kept the pipeline simple. |
| **Chip Huyen** | `linkedin.com/in/chiphuyen` | Kept the SQL store, vector index, router, and Streamlit frontend separated cleanly so each piece is easy to debug. |
| **Hamel Husain** | `linkedin.com/in/hamelhusain` | Audited the test questions against ground-truth data before trusting metrics and did proper error analysis on `Q30`, `Q38`, and `Q40`. |
