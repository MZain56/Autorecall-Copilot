import os
import sys
import json
import duckdb
import pandas as pd
import streamlit as st

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.agent.agent_router import run_agentic_rag

DB_PATH = os.path.join(PROJECT_ROOT, 'data', 'processed', 'autorecall.duckdb')
EVAL_PATH = os.path.join(PROJECT_ROOT, 'eval', 'evaluation_results_3way.json')

st.set_page_config(
    page_title="AutoRecall Copilot | Vehicle Defect Assistant",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ AutoRecall Copilot")
st.caption("An Evaluated Agentic RAG System for Early Detection of Car and Motorcycle Defects (Official NHTSA ODI 2015–2025)")

@st.cache_data
def load_dataset_stats():
    con = duckdb.connect(DB_PATH, read_only=True)
    cmpl_stats = con.execute("SELECT vehicle_category, COUNT(*) FROM complaints_clean GROUP BY 1").fetchall()
    rcl_stats = con.execute("SELECT vehicle_category, COUNT(DISTINCT CAMPNO) FROM recalls_clean GROUP BY 1").fetchall()
    moto_crash = con.execute("SELECT COUNT(*) FROM complaints_clean WHERE vehicle_category='motorcycle' AND CRASH='Y'").fetchone()[0]
    con.close()
    return dict(cmpl_stats), dict(rcl_stats), moto_crash

@st.cache_data
def load_eval_results():
    if os.path.exists(EVAL_PATH):
        with open(EVAL_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return None

cmpl_stats, rcl_stats, moto_crash = load_dataset_stats()
eval_data = load_eval_results()

# Sidebar metrics
with st.sidebar:
    st.header("NHTSA Database Scope")
    total_cmpl = sum(cmpl_stats.values())
    moto_cmpl = cmpl_stats.get("motorcycle", 0)
    st.metric("Total Complaints (2015–2025)", f"{total_cmpl:,}")
    st.metric("Motorcycle Complaints", f"{moto_cmpl:,}", f"{moto_crash} crashes ({moto_crash/max(moto_cmpl,1)*100:.1f}%)")
    st.metric("Car Complaints", f"{cmpl_stats.get('passenger_car', 0):,}")
    st.divider()
    st.markdown("**Architecture**")
    st.markdown("- **SQL Engine:** DuckDB (sub-50ms aggregations)")
    st.markdown("- **Vector Store:** ChromaDB (`all-MiniLM-L6-v2`)")
    st.markdown("- **Domain Gating:** Automatic car vs. motorcycle isolation")
    st.markdown("- **Citation Audit:** Mandatory `CMPLID` & `CAMPNO` check")

tab_copilot, tab_eval = st.tabs(["🔎 Interactive Safety Copilot", "📊 3-Way Evaluation Benchmark (45Q)"])

with tab_copilot:
    st.subheader("Ask a Vehicle Safety Question")
    sample_queries = [
        "Select a sample engineering question...",
        "How many total complaints were filed for BMW motorcycle brake issues across model years 2018 to 2022?",
        "What symptoms do riders describe regarding rear brake failure on BMW R-series motorcycles?",
        "How many clutch complaints were filed for 2017-2019 Harley-Davidson motorcycles, what fails, and what was the NHTSA recall campaign number?",
        "How many suspension complaints were logged for 2020-2023 Tesla Model 3/Y, what fails physically, and what recalls exist?",
        "What is the brake complaint volume for 2015-2020 Ford F-150 trucks, what is the master cylinder defect, and what is the NHTSA recall campaign?"
    ]
    selected = st.selectbox("Quick Examples (5 Verified Demo Queries)", sample_queries)
    default_q = "" if selected == sample_queries[0] else selected
    user_query = st.text_input("Or enter your own natural-language safety query:", value=default_q, placeholder="e.g., How many battery complaints exist for Chevrolet Bolt EV and what recalls were issued?")

    if st.button("Run AutoRecall Copilot", type="primary") and user_query.strip():
        with st.spinner("Routing query across DuckDB SQL & ChromaDB Vector Index..."):
            res = run_agentic_rag(user_query.strip(), top_k=5)

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Agent Route", res["route"].upper())
        col2.metric("Domain Gate", (res["entities"].get("vehicle_category") or "all").replace("_", " ").title())
        col3.metric("Faithfulness", f"{res['faithfulness']*100:.0f}%")
        col4.metric("Latency", f"{res['latency_ms']} ms")

        st.markdown("### Grounded Answer")
        st.success(res["answer"])

        c_left, c_right = st.columns(2)
        with c_left:
            st.markdown("#### Verified Citations")
            st.write("**Complaint IDs (`CMPLID`):**", ", ".join(res["cited_cmplids"]) if res["cited_cmplids"] else "None")
            st.write("**Recall Campaigns (`CAMPNO`):**", ", ".join(res["cited_campnos"]) if res["cited_campnos"] else "None")

            if res["sql_queries"]:
                st.markdown("#### Executed DuckDB SQL")
                for sq in res["sql_queries"]:
                    st.code(sq, language="sql")

        with c_right:
            st.markdown("#### Retrieved Complaint Evidence (ChromaDB)")
            if res["vector_hits"]:
                for hit in res["vector_hits"]:
                    with st.expander(f"CMPLID {hit['cmplid']} | {hit['make']} {hit['model']} ({hit['year']}) — Sim: {hit['similarity']}"):
                        st.write(hit["text"])
            else:
                st.info("Vector retrieval was skipped by the router for this pure SQL query.")

with tab_eval:
    st.subheader("Three-Way Comparative Benchmark (Plain LLM vs. Basic RAG vs. Agentic RAG)")
    if eval_data:
        s = eval_data["summary"]
        rows = []
        for label, key in [("Plain LLM (Zero-Shot)", "plain_llm"), ("Basic RAG (Top-5 Ungated)", "basic_rag"), ("Agentic RAG (AutoRecall Copilot)", "agentic_rag")]:
            m = s[key]
            rows.append({
                "System": label,
                "Overall (%)": m["overall_correctness"],
                "Text (%)": m["text_correctness"],
                "SQL (%)": m["sql_correctness"],
                "Mixed (%)": m["mixed_correctness"],
                "Motorcycle (%)": m["motorcycle_correctness"],
                "Exact Count (%)": m["exact_count_accuracy"],
                "Hit@5 (%)": m["retrieval_hit_at_5"],
                "Faithfulness (%)": m["faithfulness"],
                "Avg Latency (ms)": m["avg_latency_ms"]
            })
        df_summary = pd.DataFrame(rows)
        st.dataframe(df_summary, use_container_width=True, hide_index=True)

        gain = s["mixed_gain_over_basic_rag_pp"]
        st.metric("Mixed-Query Improvement over Basic RAG (Objective O4 Target: >= +10.0 pp)", f"+{gain} pp", "Target Met" if s["objective_o4_target_met"] else "Below Target")

        st.markdown("### Per-Question Inspection (All 45 Benchmark Questions)")
        filter_cat = st.multiselect("Filter by Category", ["text", "sql", "mixed"], default=["text", "sql", "mixed"])
        q_rows = []
        for e in eval_data["evaluations"]:
            if e["category"] in filter_cat:
                q_rows.append({
                    "ID": e["id"],
                    "Category": e["category"],
                    "Vehicle": e["vehicle_type"],
                    "Make": e["make"],
                    "Question": e["question"],
                    "Plain LLM (%)": round(e["plain_llm"]["answer_correctness"] * 100, 0),
                    "Basic RAG (%)": round(e["basic_rag"]["answer_correctness"] * 100, 0),
                    "Agentic RAG (%)": round(e["agentic_rag"]["answer_correctness"] * 100, 0),
                    "Route": e["agentic_rag"]["route"],
                    "Agentic Citations": ", ".join(e["agentic_rag"]["cited_cmplids"][:2] + e["agentic_rag"]["cited_campnos"][:2])
                })
        st.dataframe(pd.DataFrame(q_rows), use_container_width=True, hide_index=True)
    else:
        st.warning("Evaluation file not found. Run `python eval/evaluate_models.py` to generate results.")
