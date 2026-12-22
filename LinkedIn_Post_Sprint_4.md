# LinkedIn Post 4 (Short Practitioner Caption — Release v1.0)
**Attachment:** Upload `LinkedIn_Post_4_Carousel.pdf` (via LinkedIn **"Add a document"** button) — synced to Desktop, `Sem 3`, and `assets/`

---

### Copy-Paste Post Body (~850 characters):

Fixing 3 silent SQL bugs pushed my automotive safety assistant from 95.4% to 98.3%—and hit 100.0% on all 30 quantitative and hybrid test queries.

Before shipping AutoRecall Copilot v1.0 over 1,006,636 NHTSA complaints and 209,408 recall entries, auditing sub-100% answers exposed 3 bugs no static test would have caught:

• A phrase-matching check dropped a valid DuckDB recall count from the final reply.
• Sorting recalls newest-first (`CAMPNO DESC`) buried major 2015–2020 campaigns behind 2025 filings.
• Filtering strictly on vehicle model year missed recalls announced *during* that window for older model years.

Replacing `LIMIT 8` sorting with component, keyword, and dual-year overlap scoring solved all 3 without hardcoding a single test ID—and 8 automated `pytest` guardrails now keep it locked in.

Full benchmark and root-cause breakdown in the slides below 👇

What is the sneakiest SQL sorting or date-column quirk you caught right before release?

#MachineLearning #AgenticRAG #DuckDB #DataEngineering #SoftwareTesting

---

### Paste This Immediately as the First Comment:

Full release (relevance-ranked recall SQL, `tests/test_agent_router.py`, 45-question benchmark, and Streamlit app) is open on GitHub: https://github.com/MZain56/Autorecall-Copilot
