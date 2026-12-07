# LinkedIn Post 3 (Sprint 3 Deliverable — Concise Version)
**Topic:** Turning 0.0% Exact-Count RAG into 96.7% with an Agentic SQL Router  
**Author:** Mohammed Zain  
**Context:** Capstone Project — AutoRecall Copilot (MSc Data Science, University of Europe for Applied Sciences)  
**Date:** 7 December 2026  

---

### Copy-Paste Text for LinkedIn Post:

Routing counting queries to DuckDB SQL pushed mixed-query accuracy in AutoRecall Copilot from 40.0% to 98.0%, and cut average latency from 252 ms to 220 ms.

Over 1,006,636 official NHTSA complaints and 209,408 recall entries, I compared three setups on 45 verified safety questions:

- Plain LLM: 26.7% overall (0.0% exact counts, 0.0% citations)
- Basic RAG (top-5 ChromaDB): 41.7% overall (0.0% exact counts, 252 ms)
- Agentic RAG (SQL + filtered ChromaDB): 95.4% overall (96.7% exact counts, 100% verified citations, 220 ms)

Best part: testing against real records caught 3 genuine bugs before feature freeze:
1. A silent 'car' vs 'passenger_car' filter typo that left 0 cars in ChromaDB (rebuilt cleanly to 10,960 complaints).
2. A dropped recall count on Q30 in the final text formatter.
3. Newest-first SQL sorting (LIMIT 8) hiding older Ford and Hyundai recalls behind 2025 filings.

Benchmarking early doesn't just measure accuracy—it points straight to where your pipeline breaks.

How do you catch silent retrieval or SQL ranking bugs in your RAG apps?

#DataScience #RAG #DuckDB #ChromaDB #MachineLearning #VehicleSafety
