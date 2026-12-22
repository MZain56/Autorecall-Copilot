# LinkedIn Post 4 (Practitioner Lesson — Release v1.0)
**Topic:** Closing the Last 3 Failure Modes in Hybrid SQL + Vector RAG (`95.4% to 98.3%`)  
**Attachment:** Upload `LinkedIn_Post_4_Carousel.pdf` (via LinkedIn **"Add a document"** button) — synced to Desktop, `Sem 3`, and `assets/`

---

### Copy-Paste Post Body:

Fixing 3 silent SQL and sorting bugs pushed AutoRecall Copilot from 95.4% to 98.3% overall across a 45-question automotive safety benchmark—with 100.0% accuracy on all 30 quantitative and hybrid queries.

Most evaluation runs stop once the headline metric looks good. Before locking v1.0 on 1,006,636 NHTSA complaints and 209,408 recall entries, I audited every sub-100% answer to fix the root causes without hardcoding a single test ID:

1. Compound count drops: DuckDB already computed 285 complaints and 18 recalls for KTM motorcycles, yet the response omitted `18` because my formatter matched one rigid phrase. Switching to flag-based checks fixed it (`0% to 100%`).
2. Newest-first sorting bias: `ORDER BY CAMPNO DESC LIMIT 8` filled all 8 slots on Ford F-150 with 2025 filings, hiding landmark master cylinder recall `20V332000`. Scoring component name matches, defect keywords, and campaign breadth moved `20V332000` back to #1 (`85% to 100%`).
3. A real NHTSA date-column trap: Filtering recalls strictly by vehicle model year (`2015–2019`) erased Hyundai engine recalls `15V568000` and `17V226000`—because both were announced in 2015 and 2017 (`RCDATE`) for MY 2011–2014 cars. Scoring either model-year or announcement-year overlap fixed it cleanly across all 15 hybrid queries (`85% to 100%`).

Final 45-Question Benchmark Results:
• Plain LLM: 26.7% overall | 0.0% exact counts
• Basic RAG (Top-5 vectors): 41.7% overall | 40.0% hybrid | 260.3 ms
• Agentic RAG v1.0 (DuckDB + gated ChromaDB): 98.3% overall | 100.0% hybrid (+60.0 pp) | 100.0% verified citations | 232.7 ms
• Automated guardrails: 8/8 `pytest` checks covering routing, word boundaries, SQL filters, and fake-ID rejection

Evaluating on messy federal tables doesn't just measure accuracy—it exposes the exact sorting and date-schema edge cases that break RAG in production.

What is the sneakiest sorting or date-column bug you caught in a data pipeline right before release?

#MachineLearning #AgenticRAG #DuckDB #DataEngineering #SoftwareTesting

---

### Paste This Immediately as the First Comment:

Full release (relevance-ranked recall SQL, `tests/test_agent_router.py`, 45-question NHTSA benchmark, and interactive Streamlit app) is open on GitHub: https://github.com/MZain56/Autorecall-Copilot
