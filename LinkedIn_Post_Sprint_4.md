# LinkedIn Post 4 (Eye-Catching Copy — Release v1.0)
**Attachment:** Upload `LinkedIn_Post_4_Carousel.pdf` (via LinkedIn **"Add a document"** button) — synced to Desktop, `Sem 3`, and `assets/`

---

### Copy-Paste Post Body (Ready for LinkedIn — No Markdown Symbols):

ORDER BY newest silently broke my RAG pipeline on 1,006,636 safety records.

Fixing that—plus two small SQL bugs—pushed AutoRecall Copilot from 95.4% to 100.0% on all 30 counting and hybrid queries.

Most evaluation runs stop once the headline number looks high. Auditing the last 4.6% exposed 3 real-world traps before shipping v1.0:

1️⃣ Dropped output: DuckDB computed the right recall count (18), then a rigid phrase check omitted it (0% → 100%).
2️⃣ Recency bias: Sorting recalls newest-first buried landmark 2015–2020 F-150 recalls behind 2025 filings (85% → 100%).
3️⃣ Date-column quirk: Filtering strictly on vehicle model year erased recalls announced during that window for older Hyundai models (85% → 100%).

Replacing recency sorting with component, keyword, and dual-year scoring fixed all 3 with zero hardcoded IDs—locked in by 8 pytest guardrails at 233 ms average latency.

Swipe through the 4 slides below for the benchmark & fixes 👇

What's the sneakiest sorting or date bug you caught right before shipping?

#MachineLearning #AgenticRAG #DuckDB #DataEngineering #SoftwareTesting

---

### Paste This Immediately as the First Comment:

Full v1.0 release (relevance-ranked recall SQL, tests/test_agent_router.py, 45-question NHTSA benchmark, and Streamlit app) is open on GitHub: https://github.com/MZain56/Autorecall-Copilot
