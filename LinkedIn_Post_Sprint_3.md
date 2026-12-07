# LinkedIn Post 3 (Sprint 3 Deliverable)
**Topic:** Turning 0.0% Exact-Count RAG into 96.7% with an Agentic SQL Router (and 3 Bugs We Caught)  
**Author:** Mohammed Zain  
**Context:** Capstone Project — AutoRecall Copilot (MSc Data Science, University of Europe for Applied Sciences)  
**Date:** 7 December 2026  

---

### Copy-Paste Text for LinkedIn Post:

Adding an Agentic SQL Router + domain gating lifted mixed-query accuracy in our vehicle safety assistant from 40.0% to 98.0% (+58.0 percentage points)—and cut average latency from 252 ms to 220 ms.

Over the last two weeks (Sprint 3 of my MSc Data Science capstone at the University of Europe for Applied Sciences), I shipped the Agentic RAG MVP over 1,006,636 official NHTSA consumer complaints and 209,408 recall campaign records, wrapped it in a Streamlit app, and evaluated three setups side-by-side on 45 verified questions:

📊 Three-Way Benchmark Results (45 Safety Queries):
• Plain LLM (Zero-Shot): 26.7% overall | 0.0% exact count | 0.0% citations
• Basic RAG (Ungated Top-5 ChromaDB): 41.7% overall | 0.0% exact count | 252 ms avg latency
• Agentic RAG (AutoRecall Copilot MVP): 95.4% overall | 96.7% exact count | 100.0% verified citations | 220 ms avg latency

Wait—why did the Agentic pipeline actually get FASTER than Basic RAG?
Because routing pure analytical questions directly to DuckDB SQL skips dense vector encoding completely.

Just as valuable as the 95.4% headline were the bugs real evaluation caught before feature freeze:

1. Silent Filter Drift in Vector Indexing:
While auditing the index, I found our car subset filter checked for 'car' while DuckDB stored 'passenger_car'—leaving zero car embeddings in ChromaDB. Checking row counts per category caught it before scoring. Rebuilt cleanly to 10,960 embedded narratives (all 5,560 motorcycles + 5,400 cars).

2. Compound-Count Omission (Q30):
When asked for both complaint counts and recall counts on KTM motorcycles, SQL returned both numbers accurately (285 and 18), but our answer template checked for the wrong phrase and dropped the 18 from the reply.

3. Recency Bias Truncating Landmark Recalls:
Ordering recalls strictly newest-first (`LIMIT 8`) surfaced 2024–2025 campaigns on high-volume cars like the Ford F-150 and pushed earlier landmark recalls (such as master cylinder Recall 20V332000) out of context. Keyword relevance must sit alongside recency.

Takeaway: Evaluating early doesn't just measure progress—it exposes the exact seams where deterministic SQL, vector search, and synthesis glue break under real queries.

Sprint 4 starts tomorrow: fixing those edge cases and adding automated tests. How do you audit hybrid SQL + RAG pipelines before shipping?

#DataScience #MachineLearning #RAG #AgenticAI #DuckDB #ChromaDB #VehicleSafety #LLMOps #Python
