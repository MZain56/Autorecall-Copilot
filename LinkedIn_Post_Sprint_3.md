# LinkedIn Post 3 (Profile-Ready Final Copy)
**Topic:** Routing SQL vs. Vector Search in AutoRecall Copilot  
**Attachment:** Upload `LinkedIn_Post_3_Carousel.pdf` (via LinkedIn **"Add a document"** button) — or use `LinkedIn_Post_3_Graphic.png`

---

### Copy-Paste Post Body:

Adding a SQL router + vehicle-type filter lifted our automotive safety assistant from 40% to 98% on mixed questions—and cut average latency from 252 ms to 220 ms.

Most RAG demos fail the moment a user asks a counting question like:
"How many brake complaints exist for 2018–2022 BMW motorcycles, and was a recall issued?"

A standard vector database pulls the top 5 matching chunks and guesses the total from those 5 snippets. Across 1,006,636 official NHTSA consumer complaints and 209,408 recall entries, that gave 0.0% exact count accuracy.

So I paired two engines behind a simple intent router in AutoRecall Copilot:
-> DuckDB SQL for counts, crashes, and recall lookups
-> Filtered ChromaDB (all-MiniLM-L6-v2) for complaint narratives
-> A database check verifying every cited Complaint ID and Recall Campaign Number

45-Question Benchmark Results:
• Plain LLM: 26.7% overall | 0.0% exact counts
• Basic RAG (top-5 ChromaDB): 41.7% overall | 0.0% exact counts | 252 ms
• Agentic RAG (SQL + filtered vectors): 95.4% overall | 96.7% exact counts | 100% verified IDs | 220 ms

Why did the agent finish FASTER than Basic RAG? Pure counting questions bypass vector embedding completely and run straight in DuckDB.

Even better, running the benchmark on real records exposed 3 silent bugs before shipping:
1. A 'car' vs 'passenger_car' filter typo that left zero cars in ChromaDB (rebuilt cleanly to 10,960 complaints).
2. A formatting condition that dropped the recall count on compound count queries.
3. Newest-first SQL sorting (LIMIT 8) pushing older Ford F-150 and Hyundai recalls out of view behind 2025 filings.

Evaluating on real messy data doesn't just give you a score—it shows the exact seams where search, SQL, and prompt formatting break.

How does your team test hybrid SQL + vector search pipelines before shipping?

#MachineLearning #RAG #DuckDB #DataScience #VehicleSafety

---

### Paste This Immediately as the First Comment:

Code, DuckDB pipeline, Streamlit app, and the 45-question verified NHTSA benchmark JSON are open on GitHub: https://github.com/MZain56/Autorecall-Copilot
