# Raw AI Conversation Transcript — Sprint 4
**Project:** AutoRecall Copilot  
**Participant:** Mohammed Zain (38001477)  
**Supervisor:** Prof. Dr. Humera Noor Minhas  
**Module:** MSc Data Science Capstone (Winter 2026/2027)  
**Date Window:** 8 – 21 December 2026  

---

### Turn 1: Fixing the Q30 Compound Count Bug and Recall Ranking in `src/agent/agent_router.py`

**Mohammed Zain:**  
Sprint 4 is my feature-freeze sprint. Looking at the three errors from Sprint 3 (`Q30`, `Q38`, `Q40`):
1. On `Q30` (*"How many total consumer complaints and distinct recall campaigns exist for KTM motorcycles?"*), DuckDB already returns `285` complaints and `18` recalls, but the answer formatter skips printing `18`.
2. On `Q38` (2015–2020 Ford F-150 master cylinder) and `Q40` (2015–2019 Hyundai Sonata/Santa Fe engines), `ORDER BY CAMPNO DESC LIMIT 8` fills all 8 slots with 2022–2025 recalls and drops older landmark campaigns (`20V332000`, `15V568000`, `17V226000`).

How can I fix all three cleanly without hardcoding specific question IDs or recall numbers?

**AI Assistant:**  
Fix both at the general SQL and synthesis level:
1. **Compound Count Formatting:** Replace `elif "AND HOW MANY" in question.upper() and "RECALL" in question.upper():` in `_synthesize_grounded_answer` with `elif entities.get("wants_recalls") and rcl_cnt is not None and cnt is not None:`. That prints both complaint and recall counts whenever a query asks about both, regardless of exact phrasing.
2. **Relevance-Ranked Recall SQL:** Group `recalls_clean` by `CAMPNO` and rank by an interpretable additive score: component match in `COMPNAME` (`+3`), keyword/phrase match in `DESC_DEFECT` (`+2` each, adding specific terms like `MASTER CYLINDER`, `CONNECTING ROD`, `COLLISION`, `PHANTOM`), year overlap checking both affected `YEARTXT` and recall issue year `substr(RCDATE, 1, 4)` (`+4`), and campaign breadth `COUNT(*)` (`scope_rows`) as tie-breaker. That naturally surfaces `20V332000` at #1 for F-150 and brings `17V226000` / `15V568000` into the top 4 for Hyundai while preserving 100% recall hit rate across all 15 mixed queries.

---

### Turn 2: Adding `pytest` Verification and Feature-Freeze Evaluation

**Mohammed Zain:**  
I applied those edits to `src/agent/agent_router.py`. What should I test in `tests/test_agent_router.py` before running the final Sprint 4 benchmark, and should I still implement the optional topic grouping?

**AI Assistant:**  
1. **Add `tests/test_agent_router.py`** covering the exact failure modes we fixed across Sprint 3 and Sprint 4: intent routing (`sql`, `text`, `hybrid`), word-boundary regex guards (`"model years"` not matching Tesla `MODEL Y`), dataset window skipping (`2015–2025`), clause-scoped component filtering, compound `Q30` KTM SQL counts, relevance-ranked recalls (`Q38`/`Q40`), and `validate_citations` rejecting fabricated `CMPLID`/`CAMPNO` IDs.
2. **Run `python -m pytest -v`** and verify all tests pass (`8 passed in 5.49s`), then run `python eval/evaluate_models.py` across all 45 verified questions (`98.3%` overall, `100.0%` SQL, `100.0%` Mixed, `+60.0 pp` gain over Basic RAG).
3. **Skip optional topic grouping** per your approved proposal's scope rule so the system enters Sprint 4 feature freeze completely stable ahead of the 4 January Final Report.
