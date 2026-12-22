
from langgraph.checkpoint.memory import MemorySaver

from app.graph import (
    build_graph,
    route_decision,
    explanation,
)


def test_parallel_results_are_both_preserved():
    graph = build_graph(MemorySaver())

    result = graph.invoke(
        {
            "application": {
                "name": "Test Applicant",
                "credit_score": 700,
                "monthly_income": 50000,
                "monthly_debt": 10000,
                "requested_amount": 100000,
            },
            "findings": [],
        },
        {"configurable": {"thread_id": "test-parallel"}},
    )

    assert len(result["findings"]) == 2
    assert any("credit" in item.lower() for item in result["findings"])
    assert any("debt-to-income" in item.lower() for item in result["findings"])


def test_borderline_application_goes_to_review():
    result = route_decision({"risk_score": 60})
    assert result == "review"


def test_explanation_uses_risk_summary():
    result = explanation({
        "risk_summary": "Credit score: 620. Risk score: 60.",
        "findings": ["Below-average credit history"],
        "decision": "MANUAL_REVIEW",
    })

    assert "Credit score: 620" in result["rationale"]
    assert "Risk score: 60" in result["rationale"]
    assert "Below-average credit history" in result["rationale"]
