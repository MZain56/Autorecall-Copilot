# Progress Report 2: AutoRecall Copilot
**An Evaluated Agentic RAG System for Early Detection of Car and Motorcycle Defects**

Mohammed Zain (Matriculation No. 38001477) | Supervisor: Prof. Dr. Humera Noor Minhas  
Program: MSc Data Science, University of Europe for Applied Sciences | Reporting Period: Sprint 2, 10 to 23 November 2026

---

## 1. Summary

In Sprint 2 (10 to 23 November 2026), I set up the ChromaDB vector store, finished writing all 45 test questions in the evaluation benchmark, and ran the first baseline checks for Plain LLM and Basic RAG. Since I submitted Progress Report 1 late, I made sure to push hard on Sprint 2 tasks early so this report and its files are ready on time for Monday, 23 November 2026.

The main thing I confirmed in this sprint is simple: basic RAG cannot count. When asked about symptoms, Basic RAG got 85.0% accuracy on text questions because vector search finds matching complaint descriptions well. However, on counting questions, both Plain LLM and Basic RAG got **0.0% exact count accuracy**. Basic RAG only looks at the top 5 chunks it pulls from the vector database, so it guesses small numbers instead of counting the full dataset. Plain LLM also failed to give a single valid NHTSA Complaint ID or Recall Campaign Number (0.0% citations). These results show why the Sprint 3 agent needs a proper DuckDB SQL tool alongside vector search.

**Overall status:** On track and caught up to schedule.

---

## 2. The Project in Brief

AutoRecall Copilot is a Q&A tool that helps automotive quality and safety engineers search through official US NHTSA consumer complaints and recall tables. Rather than guessing, it is meant to check real records and show the exact Complaint ID (`CMPLID`) or Recall Campaign Number (`CAMPNO`) behind every answer.

Because this is a practical capstone project rather than a theoretical thesis, my goal is to test three systems side-by-side on the exact same 45 engineering questions:
1. **Plain LLM:** Answers directly from the model's memory with no outside files.
2. **Basic RAG:** Searches ChromaDB for the top 5 most similar complaint descriptions using `all-MiniLM-L6-v2` embeddings.
3. **Agentic RAG (planned for Sprint 3):** An assistant that routes each question to DuckDB SQL (for counts and recalls), ChromaDB (for symptom text), or both, and checks every cited record ID against the database.

The 45 questions are split evenly: 15 text questions, 15 SQL count questions, and 15 mixed questions, with 18 questions focused specifically on motorcycles.

---

## 3. Status Against the Project Plan

| Planned in Sprint 2 | Status | Details |
| :--- | :---: | :--- |
| **Vector store indexing** | **Done** | Wrote `src/retrieval/vector_store.py` using ChromaDB and `all-MiniLM-L6-v2` embeddings with vehicle-type metadata tags. |
| **Complete 45-question test set** | **Done** | Saved all 45 questions in `eval/benchmark_45q.json` (15 text, 15 SQL, 15 mixed; 18 about motorcycles) along with reference answers and record IDs. |
| **Plain LLM & Basic RAG baselines** | **Done** | Implemented both baselines in `src/agent/baselines.py` so they can run through the entire benchmark automatically. |
| **First baseline evaluation run** | **Done** | Evaluated all 45 questions and saved the numbers to `eval/baseline_results.json`. |
| **Progress Report 2 & LinkedIn post** | **Done on time** | Submitted on schedule on 23 November 2026 along with the updated GitHub code, LinkedIn post 2, and the AI chat log. |

---

## 4. What I Built and Found in Sprint 2

### 4.1 Why I Kept DuckDB and ChromaDB Separate
There are 1,006,636 complaints in `autorecall.duckdb` for the 2015–2025 window. Converting all 1 million complaints into vector embeddings on my laptop would take well over a full day of CPU time and eat up several gigabytes of memory. Instead of doing that, I kept all 1,006,636 complaints and 209,408 recall entries inside DuckDB, where SQL counts run in under 50 milliseconds. For ChromaDB, I focused on embedding motorcycle complaints and key car defect clusters so vector indexing stays fast and manageable locally.

### 4.2 Baseline Numbers Across All 45 Questions (`eval/baseline_results.json`)

| Evaluation Metric | Plain LLM | Basic RAG (Top-5) | DuckDB SQL |
| :--- | :---: | :---: | :---: |
| **Overall Accuracy** | 36.7% | 48.3% | 100.0% (SQL queries) |
| **Text Questions** | 60.0% | **85.0%** | N/A |
| **Structured SQL Questions** | 15.0% | **10.0%** | **100.0%** |
| **Mixed Questions** | 35.0% | **50.0%** | N/A |
| **Exact Count Accuracy** | **0.0%** | **0.0%** | **100.0%** |
| **Retrieval Hit Rate @ 5** | N/A | **75.6%** (86.7% text) | N/A |
| **Valid Citation Rate** | **0.0%** | **66.7%** | **100.0%** |

### 4.3 Main Takeaways from the Tests
- **Basic RAG fails at counting:** When I tested the BMW R1200GS rear brake question (*"How many complaints were filed for BMW R1200GS rear brake pressure loss between 2018 and 2022?"*), Basic RAG pulled 5 fitting complaint descriptions about soft brake pedals, then told me there were "approximately 5 complaints" because that was all it saw in its prompt. Checking DuckDB directly shows 43 verified brake complaints. Basic RAG got 0.0% exact count accuracy overall.
- **Plain LLM makes up general answers with no proof:** Even when the Plain LLM gave a decent general summary of well-known problems (like Hyundai engine knock), it could not give a single real Complaint ID or Recall Campaign Number (0.0% citation rate). Quality engineers cannot rely on answers they cannot check.
- **Car complaints bury motorcycle defects:** When searching without a `vehicle_category` filter, the million car complaints pushed motorcycle results down and dropped hit rates sharply. Filtering by vehicle type before running vector search keeps motorcycle signals visible.

---

## 5. Delays, Changes, and What I Learned

- **Getting back on schedule:** After submitting Progress Report 1 late on 22 November, I worked straight through the Sprint 2 tasks so Progress Report 2 is in on time.
- **Changing how much text gets embedded:** Originally I thought about embedding the entire complaints table into ChromaDB. Trying to run that locally showed right away how slow and heavy 1M+ embeddings are on a laptop. Moving all counting and filtering into DuckDB and keeping ChromaDB strictly for symptom text cut indexing time drastically without hurting search quality.
- **Main lesson:** Putting the 45-question test file together before building the agent made everything clearer. Instead of guessing what the agent should do, I already have exact failure numbers from Basic RAG that the Sprint 3 agent has to beat.

---

## 6. Next Steps (Sprint 3: 24 November to 7 December 2026)

- Build the Agent Router in `src/agent/` with two tools: one for DuckDB SQL queries and one for ChromaDB symptom search (with motorcycle/car filtering).
- Add a check that verifies cited `CMPLID` and `CAMPNO` numbers against DuckDB before showing the answer.
- Build a simple Streamlit app where a user can type a question, inspect the SQL query and retrieved complaint texts, and see the cited IDs.
- Run the first full comparison across Plain LLM, Basic RAG, and Agentic RAG, then submit Progress Report 3 and LinkedIn Post 3 by Monday, 7 December 2026.

---

## 7. Five Organisations That Need This Use Case

| Organisation | Why it matters to them | How it helps |
| :--- | :--- | :--- |
| **BMW Group (Munich)** | Builds both cars and motorcycles under the BMW brand. | Separating motorcycles from cars keeps low-volume bike brake issues from getting lost under car complaints. |
| **KTM AG (Mattighofen, Austria)** | Focused motorcycle maker with strict safety reporting across Europe and the US. | Lets engineers compare NHTSA defect complaints against their internal warranty issues much faster. |
| **Robert Bosch GmbH (Stuttgart)** | Supplies motorcycle ABS units and stability sensors across many brands. | Helps check whether field complaints point to a shared Bosch part or a model-specific assembly issue. |
| **NHTSA ODI (Washington D.C.)** | Reviews tens of thousands of owner complaints each year to decide on recalls. | Automates counting defect spikes while pulling representative driver descriptions at the same time. |
| **Continental AG (Hanover)** | Builds brake modulators, actuators, and electronic rider-aid sensors. | Tracks field complaints across different OEMs to spot recurring brake or sensor glitches early. |

---

## 8. Three LinkedIn Thought Leaders I Follow

| Person | LinkedIn Profile | What I took from their writing |
| :--- | :--- | :--- |
| **Eugene Yan** | `linkedin.com/in/eugeneyan` | Writes plainly about search, RAG, latency, and why naive setups fail in practice rather than hiding behind buzzwords. |
| **Chip Huyen** | `linkedin.com/in/chiphuyen` | Breaks down practical ML system design clearly, especially how storage choices (like SQL vs. vectors) affect reliability. |
| **Hamel Husain** | `linkedin.com/in/hamelhusain` | Focuses on building real task-specific test sets and looking at actual failure cases instead of trusting generic benchmarks. |
