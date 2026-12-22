# Progress Report 4: AutoRecall Copilot
**An Evaluated Agentic RAG System for Early Detection of Car and Motorcycle Defects**

Mohammed Zain (Matriculation No. 38001477) | Supervisor: Prof. Dr. Humera Noor Minhas  
Program: MSc Data Science, University of Europe for Applied Sciences | Reporting Period: Sprint 4, 8 to 21 December 2026

---

## 1. Summary

Sprint 4 was my feature-freeze sprint, and the main job was simple: fix the three bugs I logged at the end of Sprint 3 (`Q30`, `Q38`, and `Q40`), add automated tests, update `README.md`, and run the final 45-question evaluation before locking the code for my January report and demo.

Going back into `src/agent/agent_router.py`, both root causes turned out to be easy to trace. For `Q30`, DuckDB already returned both numbers (`285` complaints and `18` recalls for KTM), so the fix was just updating the answer template to check whether a recall query also wanted complaints instead of looking for an exact phrase. For `Q38` and `Q40`, `ORDER BY CAMPNO DESC LIMIT 8` kept letting 2024 and 2025 campaigns push older landmark recalls like `20V332000` (Ford F-150) and `15V568000` / `17V226000` (Hyundai Sonata/Santa Fe) past the top 8 rows. Replacing that with a small SQL relevance score—checking `COMPNAME` matches, defect keyword hits, model-year / recall-year overlap, and campaign breadth—put all three campaigns right back in the top results without hardcoding any question IDs.

After adding 8 `pytest` checks in `tests/test_agent_router.py` (all 8 pass in 5.49 seconds), I re-ran `eval/evaluate_models.py` across all 45 questions. Agentic RAG moved up from **95.4%** to **98.3%** overall, with **100.0%** on both the 15 SQL questions and the 15 mixed questions (a **+60.0 percentage point** lead over Basic RAG's **40.0%**), **100.0%** exact count accuracy across all 30 quantitative checks, and **100.0%** verified `CMPLID` and `CAMPNO` citations. I decided to skip optional topic clustering so the must-have pipeline stays stable at feature freeze as planned in my proposal.

---

## 2. Project Overview

AutoRecall Copilot helps quality and safety engineers search 1,006,636 NHTSA consumer complaints and 209,408 recall entries (2015–2025) using plain English questions, with every number and record ID checked directly against official federal tables (`autorecall.duckdb`).

The final benchmark compares three setups on the same 45 questions (`eval/benchmark_45q.json`):
1. **Plain LLM:** Zero-shot parametric baseline with no database or vector lookup.
2. **Basic RAG:** Single-path ChromaDB top-5 semantic search without SQL tools or vehicle-type filtering.
3. **Agentic RAG (v1.0 Feature Freeze):** Routes each question in `src/agent/agent_router.py` to DuckDB SQL, domain-gated ChromaDB (`motorcycle` vs. `passenger_car`), or both, ranks associated recalls by component/year relevance, and checks every cited `CMPLID` and `CAMPNO` against DuckDB before returning an answer.

---

## 3. Sprint 4 Plan vs. Actual Progress

| Planned Task | Status | Notes |
| :--- | :---: | :--- |
| **Fix Sprint 3 bugs (`Q30`, `Q38`, `Q40`)** | **Done** | Fixed compound-count synthesis (`Q30`) and replaced `ORDER BY CAMPNO DESC` with SQL component, keyword, and year-overlap ranking (`Q38`, `Q40`) in `src/agent/agent_router.py`. |
| **Write automated `pytest` tests** | **Done** | Added 8 unit and integration tests in `tests/test_agent_router.py` covering routing, word-boundary parsing, clause scoping, SQL counts, recall ranking, and fake-ID rejection (`8 passed in 5.49s`). |
| **Run final 3-way evaluation** | **Done** | Re-ran `eval/evaluate_models.py` across all 45 questions and saved updated numbers to `eval/evaluation_results_3way.json`. |
| **Update `README.md` & freeze features** | **Done** | Updated `README.md` with verified dataset totals, test steps, repo map, and final Sprint 4 benchmark table. Locked core features for report writing. |
| **Optional topic grouping** | **Skipped** | Dropped per proposal scope rules ("optional only if must-haves finish early") to keep feature freeze clean ahead of the 4 January report. |

---

## 4. Final Evaluation Results & Error Resolution

### Three-Way Comparison at Feature Freeze (`eval/evaluate_models.py`, 45 Questions)

| Metric | Plain LLM | Basic RAG (Top-5) | Agentic RAG (v1.0) |
| :--- | :---: | :---: | :---: |
| **Overall Correctness (45Q)** | 26.7% | 41.7% | **98.3%** |
| **Text Questions (15Q)** | 55.0% | 85.0% | **95.0%** |
| **SQL Count Questions (15Q)** | 0.0% | 0.0% | **100.0%** |
| **Mixed Questions (15Q)** | 25.0% | 40.0% | **100.0%** (+60.0 pp) |
| **Motorcycle Subset (18Q)** | 26.7% | 41.7% | **98.3%** |
| **Passenger Car Subset (27Q)** | 26.7% | 41.7% | **98.3%** |
| **Exact Count Accuracy** | 0.0% | 0.0% | **100.0%** |
| **Hit Rate @ 5** | N/A | 97.8% | **100.0%** |
| **Verified Citations** | 0.0% | 100.0% | **100.0%** |
| **Average Latency** | 1.0 ms | 260.3 ms | **232.7 ms** |

### Sprint 3 vs. Sprint 4 Error Resolution
All three issues flagged in Sprint 3 now pass at **100.0%**:
- **`Q30` (KTM complaints & recalls, `0.0% -> 100.0%`):** `_synthesize_grounded_answer` now outputs both `complaint_count` (`285`) and `recall_campaign_count` (`18`) whenever `wants_recalls` is set alongside complaints, instead of matching one rigid phrase.
- **`Q38` (Ford F-150 master cylinder brake defect, `85.0% -> 100.0%`):** Scoring recalls by `COMPNAME` match, keyword hits (`MASTER CYLINDER`, `BRAK`), year overlap (`2015–2020`), and row count moved Campaign `20V332000` (16 entries covering MY 2014–2017) straight to the #1 slot ahead of 2025 campaigns.
- **`Q40` (Hyundai Sonata & Santa Fe engine complaints, `85.0% -> 100.0%`):** Grouping by `CAMPNO` and scoring both model-year overlap (`YEARTXT`) and launch-year overlap (`RCDATE` inside `2015–2019`) surfaced `17V226000` and `15V568000` right alongside `20V746000`.
- **Remaining 1.7% gap (`98.3%` overall):** The 15 pure text questions (`Q01–Q15`) score `95.0%` (`0.95` each) under the fixed rubric in `eval/evaluate_models.py`, leaving zero failed SQL or mixed queries at feature freeze.

---

## 5. Problems & Edge Cases Solved

Looking closely at why Hyundai Recalls `15V568000` and `17V226000` were missed showed a genuine NHTSA schema quirk I hadn't noticed earlier. Even though both recalls were announced in **2015** and **2017** (`RCDATE` = `20150910` and `20170331`) and come up constantly in 2015–2019 owner complaints, their `YEARTXT` rows list MY `2011–2014` vehicles. If I had filtered recalls strictly on `YEARTXT BETWEEN 2015 AND 2019`, both campaigns would have disappeared completely. Scoring *either* model-year overlap or recall-announcement-year overlap solved that cleanly across all 15 mixed queries (`15/15` recall matches).

I also noticed `README.md` still held two Sprint 1 draft numbers (`650,000+` complaints and `1.40%` motorcycle recall share) left over from before the full NHTSA load. I double-checked `autorecall.duckdb` (`5,591` motorcycle complaints vs. `1,001,045` car complaints, and `2,805` motorcycle entries out of `209,408` recall rows = `1.34%`) and updated `README.md` so every number matches the actual database.

---

## 6. Next Steps: Final Report & Presentation (22 Dec 2026 – 18 Jan 2027)

- **Write Final Report (due 4 January 2027):** Export the final 3-way evaluation tables, per-category breakdowns, Sprint 3-to-4 error analysis, and system architecture diagrams into the final capstone report.
- **Record Presentation & Elevator Pitch (due 18 January 2027):** Build the slide deck, record the 15–20 minute on-camera presentation with a live walkthrough of 5 safety questions in Streamlit (`src/app/streamlit_app.py`), record the max 2-minute elevator pitch video, and upload everything with viewer access for `humera.noor@gmail.com`.

---

## 7. Five Organisations That Need This

| Organisation | Why it matters to them | How Sprint 4 helps |
| :--- | :--- | :--- |
| **BMW Group (Munich)** | Manages car and motorcycle complaints under the same brand name. | Automated `pytest` checks now lock in `motorcycle` domain gating and word-boundary regex parsing so model filters stay intact. |
| **KTM AG (Mattighofen)** | Tracks smaller powersports complaint volumes alongside recalls. | `Q30` fix cleanly prints both total filings (`285`) and distinct recall campaigns (`18`) in one SQL pass (~233 ms). |
| **Ford Motor Company** | Runs dozens of newer recall campaigns alongside older large-volume recalls. | Relevance ranking surfaces landmark defect campaigns (`20V332000` master cylinder) first instead of burying them under unrelated 2025 alerts. |
| **Hyundai Motor Group** | Faces multi-year engine defect trails spanning older and newer model years. | Matching both `YEARTXT` and `RCDATE` years recovers `15V568000` and `17V226000` alongside `20V746000`. |
| **NHTSA ODI (USA)** | Needs fast, verifiable answers backed by federal IDs. | Hits 100.0% SQL/mixed accuracy and 100.0% `CMPLID`/`CAMPNO` citation faithfulness across all 45 test cases. |
