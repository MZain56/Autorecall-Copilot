# LinkedIn Post 3 (Sprint 3 Deliverable)
**Topic:** Turning 0.0% Exact-Count RAG into 96.7% with an Agentic SQL Router (and 3 Bugs It Caught)  
**Author:** Mohammed Zain  
**Context:** Capstone Project — AutoRecall Copilot (MSc Data Science, University of Europe for Applied Sciences)  
**Date:** 7 December 2026  

---

### Copy-Paste Text for LinkedIn Post:

Adding a simple SQL router and vehicle-type filtering lifted mixed-query accuracy in our vehicle safety assistant from 40.0% to 98.0%, and actually dropped average response time from 252 ms down to 220 ms.

Over the past two weeks, I wired up the working agent for AutoRecall Copilot over 1,006,636 official NHTSA consumer complaints and 209,408 recall entries, put a Streamlit UI on top of it, and tested three setups side-by-side on 45 verified safety questions:

- Plain LLM (no database access): 26.7% overall, 0.0% exact counts, 0.0% real citations
- Basic RAG (top-5 ChromaDB search): 41.7% overall, 0.0% exact counts, 252 ms average latency
- Agentic RAG (SQL + filtered vector search): 95.4% overall, 96.7% exact counts, 100.0% verified citations, 220 ms average latency

The nice surprise was speed. Because pure counting questions go straight to DuckDB SQL instead of embedding text for ChromaDB, the agent actually finished faster than basic RAG on average.

More useful than the 95.4% headline were three real bugs the benchmark caught before feature freeze:

1. A silent filter bug in ChromaDB indexing:
My passenger car query filtered on 'car' while the table stored 'passenger_car'. Checking row counts before running the test caught that zero cars had been embedded. Fixing that gave a clean index of 10,960 real complaints (5,560 motorcycles and 5,400 cars).

2. A dropped count on Q30:
When asked for both complaint counts and recall counts on KTM motorcycles, DuckDB got both numbers right (285 and 18), but my text formatter missed the wording and forgot to print the 18.

3. Recency hiding older recalls (Q38 and Q40):
Sorting recall matches newest-first (LIMIT 8) filled the window with 2024–2025 campaigns on busy models like the Ford F-150 and pushed older landmark recalls like 20V332000 out of view.

Evaluating across real records doesn't just give you a score—it points straight to the exact string-parsing and SQL ranking bugs you wouldn't see in a quick demo.

Next up is fixing those edge cases and adding automated tests. How do you test hybrid SQL + vector search setups?

#DataScience #MachineLearning #RAG #DuckDB #ChromaDB #VehicleSafety #Python
