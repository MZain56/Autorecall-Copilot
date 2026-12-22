# LinkedIn Post 4 (Feature Freeze / Sprint 4)
**Topic:** Feature Freeze: 95.4% to 98.3% & 100% SQL/Mixed Accuracy in AutoRecall Copilot  
**Attachment:** Upload `LinkedIn_Post_4_Carousel.pdf` (via LinkedIn **"Add a document"** button) — synced to Desktop, `Sem 3`, and `assets/`

---

### Copy-Paste Post Body:

Feature freeze hit on my MSc capstone, and fixing the 3 bugs from our last evaluation pushed AutoRecall Copilot from 95.4% to 98.3% overall—with 100.0% accuracy on all 30 quantitative and hybrid safety questions.

Most benchmarks stop after getting a nice score. I wanted to see if the fixes actually held up without hardcoding a single test ID:

1. Compound count drops (`Q30`): DuckDB already returned 285 complaints and 18 recalls for KTM, yet the answer dropped `18` because my formatter matched one rigid phrase. Switching to flag-based checks fixed it (`0% to 100%`).
2. Newest-first bias (`Q38`): Sorting recalls by campaign ID filled the top 8 slots on Ford F-150 with 2025 filings, hiding landmark master cylinder recall `20V332000`. Adding component, keyword, and year-overlap scoring put `20V332000` right back at #1 (`85% to 100%`).
3. A real NHTSA date quirk (`Q40`): Filtering recalls strictly by vehicle model year (`2015–2019`) erased Hyundai engine recalls `15V568000` and `17V226000`—because they were announced in 2015 and 2017 (`RCDATE`) for MY 2011–2014 cars. Scoring both model-year and announcement-year overlap fixed it cleanly across all 15 mixed queries.

Final 45-Question Feature Freeze Results:
• Plain LLM: 26.7% overall | 0.0% exact counts
• Basic RAG (Top-5): 41.7% overall | 40.0% mixed | 260.3 ms
• Agentic RAG v1.0: 98.3% overall | 100.0% mixed (+60.0 pp) | 100.0% verified citations | 232.7 ms
• Guardrails: 8/8 `pytest` checks covering routing, word boundaries, SQL filters, and fake-ID rejection

With the codebase frozen, next up are the Final Report (4 Jan) and the live Streamlit demo presentation (18 Jan).

Have you run into a silent sorting or date-column quirk in production data pipelines that evaluation caught right before release?

#MachineLearning #AgenticRAG #DuckDB #DataScience #SoftwareTesting

---

### Paste This Immediately as the First Comment:

Full Sprint 4 update (relevance-ranked recall SQL, `tests/test_agent_router.py`, 45Q benchmark results, and Streamlit app) is up on GitHub: https://github.com/MZain56/Autorecall-Copilot
