# Raw AI Conversation Transcript — Sprint 3
**Project:** AutoRecall Copilot  
**Participant:** Mohammed Zain (38001477)  
**Supervisor:** Prof. Dr. Humera Noor Minhas  
**Module:** MSc Data Science Capstone (Winter 2026/2027)  
**Date Window:** 24 November – 7 December 2026  

---

### Turn 1: Auditing the Vector Store and Benchmark Against Real DuckDB Records

**Mohammed Zain:**  
Before I build the Sprint 3 Agentic Router and run the full three-way evaluation, I audited `autorecall.duckdb` and `chroma_index` to make sure nothing was drifting. I noticed two issues right away:
1. ChromaDB only had 1,000 motorcycle records and 0 passenger car records because `vector_store.py` filtered on `vehicle_category = 'car'`, whereas `ingest_nhtsa.py` stored `'passenger_car'`.
2. Some of the `CMPLID` and `CAMPNO` examples in `benchmark_45q.json` didn't match exact primary keys in DuckDB (for instance, `16V456000` belonged to Mack Trucks rather than KTM 1290).

How should I rebuild both the benchmark and vector store so every metric in Sprint 3 is 100% verifiable against official NHTSA data?

**AI Assistant:**  
Good catch—fixing this before the Sprint 3 evaluation prevents silent evaluation drift:
1. **Fix `src/retrieval/vector_store.py`:** Change `'car'` to `'passenger_car'`, rebuild the collection cleanly (`force_rebuild=True`), and embed all 5,560 valid motorcycle narratives plus a stratified sample of 5,400 passenger car narratives across our target makes/models (`10,960` total vectors).
2. **Ground-Truth `eval/benchmark_45q.json` Directly from DuckDB:** Query `autorecall.duckdb` programmatically to pull verified 7-digit `CMPLID`s, genuine `CAMPNO` recall codes (e.g., `20V166000` for BMW R1250/RnineT brakes, `18V734000` for Harley hydraulic clutches, `17V194000`/`16V854000` for KTM 1290, `24V113000` for Honda Goldwing/CBR fuel pumps, `20V332000` for Ford F-150 brakes), and exact `COUNT(*)` ground-truth queries matching the real schema (`MAKETXT`, `MODELTXT`, `YEARTXT`, `COMPDESC`, `CRASH`, `FIRE`).

---

### Turn 2: Designing the Intent Router, Component Scoping & Citation Validator

**Mohammed Zain:**  
I am implementing `src/agent/agent_router.py` to route between DuckDB SQL, ChromaDB vector search, or both (`hybrid`). While testing the router across all 45 questions before full evaluation, I spotted two subtle parsing bugs:
- The phrase `"model years"` matched `"MODEL Y"` in the regex and filtered a BMW motorcycle question down to 0 results!
- In multi-part questions like *"How many complaints were filed on Honda CBR1000RR and Goldwing motorcycles, what fuel pump symptoms occur..."*, the word `"fuel"` from the second half of the sentence got injected into the `COUNT(*)` SQL `WHERE` clause, cutting the complaint count from 19 down to 6.

How do I make the entity extractor and SQL builder immune to these bugs?

**AI Assistant:**  
Fix both cleanly at the parsing boundary:
1. **Word-Boundary Model Matching:** Switch model patterns to strict word boundaries (e.g., `\bMODEL\s*Y\b` instead of substring `'MODEL Y'`). That stops `"MODEL YEARS"` from falsely triggering Tesla Model Y filters.
2. **Clause-Scoped Component Filtering:** When a question starts with a counting intent (`HOW MANY`, `COUNT`, `VOLUME`), split on `,` and `?` and extract SQL component filters strictly from the clause containing the count noun (`COMPLAINT`, `CRASH`, `FILED`, `LOGGED`, `EXIST`). That keeps qualitative keywords in secondary sub-questions from distorting aggregate counts.
3. **Mandatory Citation Validation Gate:** Add `validate_citations(cmplids, campnos)` after tool execution to query `autorecall.duckdb` directly (`WHERE CMPLID IN (...)` and `WHERE CAMPNO IN (...)`) so every cited ID in the final answer is verified against official federal records.

---

### Turn 3: Analyzing the First Full 3-Way Evaluation & Error Cases (`Q30`, `Q38`, `Q40`)

**Mohammed Zain:**  
I ran `eval/evaluate_models.py` across all 45 verified questions and launched `src/app/streamlit_app.py`. Here are the first full results:
- **Plain LLM:** 26.7% overall (55.0% text, 0.0% SQL, 25.0% mixed, 0.0% citations)
- **Basic RAG:** 41.7% overall (85.0% text, 0.0% SQL, 40.0% mixed, 0.0% exact count, 252.3 ms latency)
- **Agentic RAG (MVP):** 95.4% overall (95.0% text, 93.3% SQL, 98.0% mixed, 96.7% exact count, 100.0% Hit@5, 100.0% faithfulness, 220.1 ms latency)

Inspecting the logs, 3 questions scored under 100%: `Q30` (SQL 0.0%) dropped the `18` KTM recall count in the final answer text even though SQL computed it, and `Q38` / `Q40` (Mixed 85.0%) missed older landmark recalls (`20V332000`, `15V568000`) because `ORDER BY CAMPNO DESC LIMIT 8` returned only newer 2024–2025 campaigns. Should I patch them right now or document them honestly in Progress Report 3 and fix them in Sprint 4?

**AI Assistant:**  
Document them honestly in Progress Report 3 as your Sprint 3 first-run error analysis, and fix them in Sprint 4:
1. Per your project plan, Sprint 3 is specifically for the **MVP and first full evaluation**, while Sprint 4 is dedicated to **error analysis and fixing the main failure cases**.
2. Your mixed-question gain is already **+58.0 percentage points** over Basic RAG (vs. the +10.0 pp target), and showing the exact root causes behind `Q30`, `Q38`, and `Q40` proves your evaluation framework actually finds real system weaknesses rather than rubber-stamping 100% across the board.
