import os
import sys
import pytest

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.agent.agent_router import (
    DB_PATH,
    route_intent,
    extract_entities,
    sql_query_tool,
    validate_citations,
    run_agentic_rag,
)


def test_route_intent_classification():
    assert route_intent("What symptoms do riders describe regarding rear brake failure on BMW R-series motorcycles?") == "text"
    assert route_intent("How many total complaints were filed for BMW motorcycle brake issues across model years 2018 to 2022?") == "sql"
    assert route_intent("How many distinct safety recall campaigns did Harley-Davidson record with NHTSA between 2015 and 2025?") == "sql"
    assert route_intent("How many total consumer complaints and distinct recall campaigns exist for KTM motorcycles?") == "sql"
    assert route_intent(
        "What is the brake complaint volume for 2015-2020 Ford F-150 trucks, what is the master cylinder defect, and what is the NHTSA recall campaign?"
    ) == "hybrid"


def test_word_boundary_model_years_not_tesla_model_y():
    ents = extract_entities(
        "How many total complaints were filed for BMW motorcycle brake issues across model years 2018 to 2022?"
    )
    assert ents["make"] == "BMW"
    assert ents["vehicle_category"] == "motorcycle"
    assert ents["model_tokens"] == []
    assert ents["year_start"] == 2018
    assert ents["year_end"] == 2022


def test_dataset_window_2015_2025_ignored_as_filter():
    ents = extract_entities("How many total engine complaints are logged for Hyundai vehicles in the 2015-2025 database?")
    assert ents["make"] == "HYUNDAI"
    assert ents["vehicle_category"] == "passenger_car"
    assert ents["year_start"] is None
    assert ents["year_end"] is None


def test_clause_scoped_component_filter_on_mixed_query():
    ents = extract_entities(
        "How many complaints were filed for Honda CBR1000RR and Goldwing motorcycles, what fuel pump symptoms occur, and which recall applies?"
    )
    assert ents["make"] == "HONDA"
    assert ents["vehicle_category"] == "motorcycle"
    assert ents["comp_clauses"] == []


@pytest.mark.skipif(not os.path.exists(DB_PATH), reason="DuckDB database not present")
def test_compound_sql_counts_ktm_q30():
    q = "How many total consumer complaints and distinct recall campaigns exist for KTM motorcycles?"
    res = run_agentic_rag(q, top_k=5)
    assert res["route"] == "sql"
    assert res["sql_outputs"]["complaint_count"] == 285
    assert res["sql_outputs"]["recall_campaign_count"] == 18
    assert "285" in res["answer"]
    assert "18" in res["answer"]


@pytest.mark.skipif(not os.path.exists(DB_PATH), reason="DuckDB database not present")
def test_relevance_ranked_recalls_f150_and_hyundai():
    q_f150 = (
        "What is the brake complaint volume for 2015-2020 Ford F-150 trucks, "
        "what is the master cylinder defect, and what is the NHTSA recall campaign?"
    )
    ents_f = extract_entities(q_f150)
    sql_f = sql_query_tool(q_f150, ents_f)
    assert sql_f["outputs"]["complaint_count"] == 850
    assert "20V332000" in [r["campno"] for r in sql_f["recalls"]]

    q_hyun = (
        "What is the engine complaint count for 2015-2019 Hyundai Sonata and Santa Fe models, "
        "what symptoms occur, and which recall campaigns apply?"
    )
    ents_h = extract_entities(q_hyun)
    sql_h = sql_query_tool(q_hyun, ents_h)
    assert sql_h["outputs"]["complaint_count"] == 3296
    campnos_h = [r["campno"] for r in sql_h["recalls"]]
    assert "15V568000" in campnos_h or "17V226000" in campnos_h


@pytest.mark.skipif(not os.path.exists(DB_PATH), reason="DuckDB database not present")
def test_citation_validator_blocks_fabricated_ids():
    check = validate_citations(["1163009", "999999999"], ["20V332000", "99V999000"])
    assert "1163009" in check["verified_cmplids"]
    assert "999999999" not in check["verified_cmplids"]
    assert "20V332000" in check["verified_campnos"]
    assert "99V999000" not in check["verified_campnos"]
    assert check["total_cited"] == 4
    assert check["total_verified"] == 2
    assert check["faithfulness"] == 0.5


@pytest.mark.skipif(not os.path.exists(DB_PATH), reason="DuckDB database not present")
def test_end_to_end_agentic_rag_hybrid_citations():
    q = "How many clutch complaints were filed for 2017-2019 Harley-Davidson motorcycles, what fails, and what was the NHTSA recall campaign number?"
    res = run_agentic_rag(q, top_k=5)
    assert res["route"] == "hybrid"
    assert res["entities"]["vehicle_category"] == "motorcycle"
    assert res["faithfulness"] == 1.0
    assert "18V734000" in res["cited_campnos"]
    assert len(res["cited_cmplids"]) > 0
