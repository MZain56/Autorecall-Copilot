# Progress Report 2: AutoRecall Copilot
**An Evaluated Agentic RAG System for Early Detection of Car and Motorcycle Defects**

Mohammed Zain (Matriculation No. 38001477) | Supervisor: Prof. Dr. Humera Noor Minhas  
Program: MSc Data Science, University of Europe for Applied Sciences | Reporting Period: Sprint 2, 10 to 23 November 2026

---

## 1. Summary

For Sprint 2 (10 to 23 November 2026), my focus was getting the vector store built, finishing all 45 test questions, and running the two baseline systems before Monday's deadline. Progress Report 1 went in late, so I started Sprint 2 work early to make sure this one wasn't delayed.

Right away, the baseline numbers showed something interesting. Basic RAG handled symptom questions pretty well (85.0% accuracy) since vector similarity matches complaint wording cleanly. Counting questions were a completely different story though. Both Plain LLM and Basic RAG got **0.0% exact count accuracy**. Why? Because Basic RAG only pulls 5 text chunks into the prompt, so it just guesses small counts from those 5 snippets instead of scanning the dataset. Plain LLM also had a **0.0% valid citation rate** since it can't look up real NHTSA Complaint IDs or Recall Campaign Numbers. That makes the Sprint 3 DuckDB SQL agent necessary if anyone wants numbers they can trust.

Overall status: caught up and back on schedule.

---

## 2. Project Overview

AutoRecall Copilot helps quality and safety engineers look up US NHTSA consumer complaints and safety recalls using plain English. Every answer is supposed to point back to real Complaint IDs (`CMPLID`) or Recall Campaign Numbers (`CAMPNO`).

Since this is an applied capstone rather than a theory thesis, I'm comparing three setups on the exact same 45 questions:
1. **Plain LLM:** Answers straight from model memory with no data attached.
2. **Basic RAG:** Pulls the 5 closest complaint texts from ChromaDB using `all-MiniLM-L6-v2`.
3. **Agentic RAG (Sprint 3):** Routes each question to DuckDB SQL, ChromaDB vector search, or both, then checks every cited ID against DuckDB.

There are 15 text questions, 15 SQL count questions, and 15 mixed questions (18 are about motorcycles).

---

## 3. Sprint 2 Plan vs. Actual Progress

| Planned Task | Status | Notes |
| :--- | :---: | :--- |
| **Vector store indexing** | **Done** | Built `src/retrieval/vector_store.py` with ChromaDB, `all-MiniLM-L6-v2`, and vehicle-type metadata tags. |
| **Finish 45 test questions** | **Done** | Saved `eval/benchmark_45q.json` with 45 questions (15 text, 15 SQL, 15 mixed; 18 motorcycles) and reference answers. |
| **Plain LLM & Basic RAG baselines** | **Done** | Added both baselines in `src/agent/baselines.py`. |
| **Run baseline evaluation** | **Done** | Tested all 45 questions and logged scores in `eval/baseline_results.json`. |
| **Progress Report 2 & LinkedIn post** | **Done** | Ready on time for 23 November 2026, pushed to GitHub with Sprint 2 AI chat notes. |

---

## 4. What I Did and Found in Sprint 2

### Splitting DuckDB and ChromaDB
`autorecall.duckdb` holds 1,006,636 complaints and 209,408 recall entries for 2015–2025. Embedding all one million complaints on my laptop CPU wasn't realistic. It would have taken over a day and burned gigabytes of RAM. So I kept the full million-row tables in DuckDB, where SQL counts finish in under 50 milliseconds, and used ChromaDB only for motorcycle complaints plus targeted passenger car clusters.

### Baseline Numbers (`eval/baseline_results.json`)

| Metric | Plain LLM | Basic RAG (Top-5) | DuckDB SQL |
| :--- | :---: | :---: | :---: |
| **Overall Accuracy** | 36.7% | 48.3% | 100.0% (SQL queries) |
| **Text Questions** | 60.0% | **85.0%** | N/A |
| **SQL Questions** | 15.0% | **10.0%** | **100.0%** |
| **Mixed Questions** | 35.0% | **50.0%** | N/A |
| **Exact Count Accuracy** | **0.0%** | **0.0%** | **100.0%** |
| **Hit Rate @ 5** | N/A | **75.6%** (86.7% text) | N/A |
| **Valid Citations** | **0.0%** | **66.7%** | **100.0%** |

### What Stood Out
When I tested Basic RAG on BMW R1200GS rear brake complaints (*"How many complaints were filed for BMW R1200GS rear brake pressure loss between 2018 and 2022?"*), it pulled 5 real complaints describing soft brake pedals. Then it answered *"around 5 complaints"* because 5 chunks were all it saw. Checking DuckDB directly gives 43 brake complaints. Plain LLM had the opposite problem: it knew general stories about famous recalls (like Hyundai engines), but couldn't give one real `CMPLID` or `CAMPNO`. Also, leaving `vehicle_category` unfiltered inside ChromaDB lets the million car complaints bury the 5,591 motorcycle records, so motorcycle filtering has to stay on by default.

---

## 5. Delays, Changes, and Takeaways

Submitting Report 1 late on 22 November was my own poor time planning, so I pushed hard this sprint to turn Report 2 in on time. Architecture-wise, dropping full 1M-row vector embedding in favor of DuckDB + targeted ChromaDB indexing was the biggest change from my early notes. It saved hours of compute with zero downside on count accuracy. Building the 45-question file early also helped a lot. Now I have exact failure metrics that Sprint 3 needs to beat.

---

## 6. Plan for Sprint 3 (24 November to 7 December 2026)

- Write the agent router in `src/agent/` so counting questions run DuckDB SQL and symptom questions run filtered ChromaDB search.
- Add an ID check against DuckDB before returning any `CMPLID` or `CAMPNO` to the user.
- Put together a Streamlit app showing the answer, SQL used, retrieved complaints, and verified IDs.
- Run the three-way evaluation across all 45 questions and submit Progress Report 3 + LinkedIn Post 3 on 7 December 2026.

---

## 7. Five Organisations That Need This

| Organisation | Why it matters to them | How it helps |
| :--- | :--- | :--- |
| **BMW Group (Munich)** | Sells both cars and motorcycles under `BMW`. | Filtering bikes away from cars stops low-volume brake issues from being buried. |
| **KTM AG (Austria)** | Focused motorcycle OEM dealing with strict US and EU safety rules. | Helps safety teams cross-check NHTSA complaint trends against warranty reports faster. |
| **Robert Bosch GmbH** | Builds motorcycle ABS and stability units for multiple brands. | Makes it easier to see if brake complaints point to a shared part or one bike model. |
| **NHTSA ODI (USA)** | Reviews tens of thousands of owner filings every year. | Combines exact failure counts with symptom text in one place. |
| **Continental AG** | Supplies brake actuators and electronic rider-aid sensors. | Tracks field complaints across OEMs to catch hardware issues sooner. |

---

## 8. Three LinkedIn Thought Leaders I Follow

| Person | Profile | What I took from them |
| :--- | :--- | :--- |
| **Eugene Yan** | `linkedin.com/in/eugeneyan` | Explains RAG trade-offs and latency clearly instead of hiding behind hype. |
| **Chip Huyen** | `linkedin.com/in/chiphuyen` | Shows why boring storage decisions (like SQL alongside vectors) matter in real ML systems. |
| **Hamel Husain** | `linkedin.com/in/hamelhusain` | Pushes building custom benchmarks and reading actual failure cases instead of trusting generic leaderboards. |
