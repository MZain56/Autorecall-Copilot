# Progress Report 4: AutoRecall Copilot
**An Evaluated Agentic RAG System for Early Detection of Car and Motorcycle Defects**

Mohammed Zain (Matriculation No. 38001477) | Supervisor: Prof. Dr. Humera Noor Minhas  
Program: MSc Data Science, University of Europe for Applied Sciences  
Reporting period: Sprint 4, 8 to 21 December 2026

---

## 1. Summary

Sprint 4 was my feature-freeze sprint. I had to fix the bugs I logged at the end of Sprint 3, which were Q30 and a pair of recall-ranking problems (Q38 and Q40). I also had to add automated tests, update README.md and run the final 45-question evaluation before locking the code for my January report and demo.

When I went back into `src/agent/agent_router.py`, both root causes were easy to trace. For Q30, DuckDB already returned both numbers for KTM (285 complaints and 18 recalls). The problem was the answer template, which looked for an exact phrase. I changed it to check whether a recall query also asks for complaints.

For Q38 and Q40, `ORDER BY CAMPNO DESC LIMIT 8` let 2024 and 2025 campaigns push older landmark recalls past the top 8 rows. These were 20V332000 (Ford F-150) and 15V568000 / 17V226000 (Hyundai Sonata/Santa Fe). I replaced the ordering with a small SQL relevance score that checks COMPNAME matches, defect keyword hits, model-year / recall-year overlap and campaign breadth. All three campaigns came back into the top results, and I did not hardcode any question IDs.

I then added 8 pytest checks in `tests/test_agent_router.py`, and all 8 pass in 5.49 seconds. After that I re-ran `eval/evaluate_models.py` on all 45 questions. Agentic RAG went from 95.4% to 98.3% overall. It scored 100.0% on the 15 SQL questions and on the 15 mixed questions, where it is 60.0 percentage points ahead of Basic RAG (40.0%). Exact count accuracy was 100.0% across all 30 quantitative checks, with 100.0% verified CMPLID and CAMPNO citations.

I skipped the optional topic clustering. This keeps the must-have pipeline stable at feature freeze, as I planned in my proposal.

---

## 2. Project overview

AutoRecall Copilot helps quality and safety engineers search NHTSA data from 2015 to 2025 with plain English questions. The data has 1,006,636 consumer complaints and 209,408 recall entries. Every number and record ID is checked directly against the official federal tables (`autorecall.duckdb`).

The final benchmark runs the same 45 questions (`eval/benchmark_45q.json`) on each setup. The first is a Plain LLM, a zero-shot parametric baseline with no database or vector lookup. Basic RAG uses single-path ChromaDB top-5 semantic search, without SQL tools or vehicle-type filtering.

The last is Agentic RAG (v1.0 Feature Freeze). It routes each query to DuckDB SQL or domain-gated ChromaDB, and to both when needed. It ranks recalls by component and year relevance. Before replying, it checks every cited CMPLID and CAMPNO against DuckDB.

---

## 3. Sprint 4 plan vs. actual progress

| Planned task | Status | Notes |
| :--- | :---: | :--- |
| **Fix Sprint 3 bugs (Q30, Q38, Q40)** | **Done** | Fixed compound-count synthesis (Q30). Replaced CAMPNO DESC with SQL ranking on component and keyword matches plus year overlap (Q38, Q40) in `src/agent/agent_router.py`. |
| **Write automated pytest tests** | **Done** | Added 8 unit and integration tests in `tests/test_agent_router.py`. They cover routing, word-boundary parsing, clause scoping, SQL counts, recall ranking and fake-ID rejection (8 passed in 5.49s). |
| **Run final 3-way evaluation** | **Done** | Re-ran `eval/evaluate_models.py` on all 45 questions and saved the new numbers to `eval/evaluation_results_3way.json`. |
| **Update README.md and freeze features** | **Done** | Updated README.md with verified dataset totals, test steps, a repo map and the final Sprint 4 benchmark table. Locked core features for report writing. |
| **Optional topic grouping** | **Skipped** | Dropped under the proposal's scope rules to keep the feature freeze clean before the 4 January final report. |

---

## 4. Final evaluation results and error fixes

Three-way comparison at feature freeze (`eval/evaluate_models.py`, 45 questions):

| Metric | Plain LLM | Basic RAG (Top-5) | Agentic RAG (v1.0) |
| :--- | :---: | :---: | :---: |
| **Overall correctness (45Q)** | 26.7% | 41.7% | 98.3% |
| **Text questions (15Q)** | 55.0% | 85.0% | 95.0% |
| **SQL count questions (15Q)** | 0.0% | 0.0% | 100.0% |
| **Mixed questions (15Q)** | 25.0% | 40.0% | 100.0% (+60.0 pp) |
| **Motorcycle subset (18Q)** | 26.7% | 41.7% | 98.3% |
| **Passenger car subset (27Q)** | 26.7% | 41.7% | 98.3% |
| **Exact count accuracy** | 0.0% | 0.0% | 100.0% |
| **Hit rate @ 5** | N/A | 97.8% | 100.0% |
| **Verified citations** | 0.0% | 100.0% | 100.0% |
| **Average latency** | 1.0 ms | 260.3 ms | 232.7 ms |

All three issues flagged in Sprint 3 now pass at 100.0%.

Q30 (KTM complaints and recalls) went from 0.0% to 100.0%. `_synthesize_grounded_answer` now prints `complaint_count` (285) and `recall_campaign_count` (18) whenever `wants_recalls` is set alongside complaints.

Q38 (Ford F-150 master cylinder brake defect) went from 85.0% to 100.0%. Recalls are now scored by COMPNAME match, keyword hits (MASTER CYLINDER, BRAK), year overlap (2015-2020) and row count. This moved Campaign 20V332000 to #1, ahead of the 2025 campaigns.

Q40 (Hyundai Sonata and Santa Fe engines) went from 85.0% to 100.0%. Grouping by CAMPNO and matching both model-year and launch-year (RCDATE) overlap brought up 17V226000 and 15V568000 alongside 20V746000.

The remaining 1.7% gap comes from the 15 pure text questions, which score 0.95 each under the fixed rubric.

---

## 5. Problems and edge cases solved

Checking why Hyundai recalls 15V568000 and 17V226000 were missed showed me an NHTSA schema quirk I had not noticed before. The recalls were announced in 2015 and 2017 (RCDATE = 20150910 and 20170331), and they come up constantly in owner complaints from 2015 to 2019. Their YEARTXT rows, however, list MY 2011-2014 vehicles. A strict filter on YEARTXT BETWEEN 2015 AND 2019 would have removed both campaigns. Scoring either model-year overlap or announcement-year overlap solved this across the mixed queries (15/15 recall matches).

I also noticed that README.md still had two draft numbers from Sprint 1, from before the full NHTSA load: 650,000+ complaints and a 1.40% motorcycle recall share. I checked `autorecall.duckdb` again. It has 5,591 motorcycle complaints and 1,001,045 car complaints. Motorcycles make up 2,805 of the 209,408 recall rows (1.34%). I updated README.md so every number matches the database.

---

## 6. Next steps: final report and presentation (22 December 2026 to 18 January 2027)

Write the final report (due 4 January 2027). I will export the final 3-way evaluation tables, per-category breakdowns, the Sprint 3 to 4 error analysis and system architecture diagrams into the capstone report.

Record the presentation and elevator pitch (due 18 January 2027). I will build the slide deck and record a 15 to 20 minute on-camera presentation with a live walkthrough of 5 safety questions in Streamlit (`src/app/streamlit_app.py`). I will also record an elevator pitch video of up to 2 minutes, then upload everything with viewer access for `humera.noor@gmail.com`.

---

## 7. Five organisations that need this

| Organisation | Why it matters to them | How Sprint 4 helps |
| :--- | :--- | :--- |
| **BMW Group (Munich)** | Manages car and motorcycle complaints under the same brand name. | Automated pytest checks now lock in motorcycle domain gating and word-boundary regex parsing, so model filters stay intact. |
| **KTM AG (Mattighofen)** | Tracks smaller powersports complaint volumes alongside recalls. | The Q30 fix prints total filings (285) and distinct recall campaigns (18) in one SQL pass (~233 ms). |
| **Ford Motor Company** | Runs dozens of newer recall campaigns alongside older large-volume recalls. | Relevance ranking now puts landmark defect campaigns (20V332000 master cylinder) first, above the 2025 alerts. |
| **Hyundai Motor Group** | Faces multi-year engine defect trails across older and newer model years. | Matching both YEARTXT and RCDATE years recovers 15V568000 and 17V226000 alongside 20V746000. |
| **NHTSA ODI (USA)** | Needs fast, verifiable answers backed by federal IDs. | Reaches 100.0% SQL and mixed accuracy. CMPLID/CAMPNO citation faithfulness is 100.0% across all 45 test cases. |
