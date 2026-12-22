
from langgraph.graph import StateGraph, START, END
from app.state import LoanState


def intake(state: LoanState):
    app = state["application"]
    return {
        "applicant_name": app["name"],
        "credit_score": int(app["credit_score"]),
        "monthly_income": float(app["monthly_income"]),
        "monthly_debt": float(app["monthly_debt"]),
        "requested_amount": float(app["requested_amount"]),
    }


def credit_check(state: LoanState):
    score = state["credit_score"]

    if score < 580:
        finding = "Poor credit history"
    elif score < 650:
        finding = "Below-average credit history"
    else:
        finding = "Acceptable credit history"

    return {"findings": [finding]}


def affordability_check(state: LoanState):
    income = state["monthly_income"]
    debt = state["monthly_debt"]

    dti = debt / income if income > 0 else 1.0

    if dti > 0.50:
        finding = "High debt-to-income ratio"
    elif dti > 0.36:
        finding = "Moderate debt-to-income ratio"
    else:
        finding = "Healthy debt-to-income ratio"

    return {
        "dti_ratio": round(dti, 3),
        "findings": [finding],
    }


def aggregate(state: LoanState):
    credit = state["credit_score"]
    dti = state["dti_ratio"]
    amount = state["requested_amount"]
    income = state["monthly_income"]

    risk = 0

    if credit < 580:
        risk += 45
    elif credit < 650:
        risk += 25
    else:
        risk += 5

    if dti > 0.50:
        risk += 35
    elif dti > 0.36:
        risk += 20
    else:
        risk += 5

    if amount > income * 6:
        risk += 20

    risk_summary = (
        f"Credit score: {credit}. "
        f"Debt-to-income ratio: {dti:.1%}. "
        f"Requested loan: {amount:.0f}. "
        f"Risk score: {risk}."
    )

    return {
        "risk_score": risk,
        "risk_summary": risk_summary,
    }


def route_decision(state: LoanState):
    score = state["risk_score"]

    if score <= 30:
        return "approve"
    elif score <= 60:
        return "review"
    else:
        return "reject"


def approve(state: LoanState):
    return {"decision": "APPROVED"}


def review(state: LoanState):
    return {"decision": "MANUAL_REVIEW"}


def reject(state: LoanState):
    return {"decision": "REJECTED"}



def explanation(state: LoanState):
    applicant = state.get("applicant_name", "Applicant")
    summary = state.get("risk_summary", "Risk assessment completed.")
    current_score = state.get("risk_score", "Not calculated")
    decision = state.get("decision", "Pending")
    findings = ", ".join(state.get("findings", []))

    rationale = (
        f"Loan screening decision for {applicant}. "
        f"{summary} "
        f"Current risk score: {current_score}. "
        f"Findings: {findings}. "
        f"Decision: {decision}."
    )

    return {"rationale": rationale}



def build_graph(checkpointer):
    workflow = StateGraph(LoanState)

    workflow.add_node("intake", intake)
    workflow.add_node("credit_check", credit_check)
    workflow.add_node("affordability_check", affordability_check)
    workflow.add_node("aggregate", aggregate)
    workflow.add_node("approve", approve)
    workflow.add_node("review", review)
    workflow.add_node("reject", reject)
    workflow.add_node("explanation", explanation)

    workflow.add_edge(START, "intake")

    # Parallel execution
    workflow.add_edge("intake", "credit_check")
    workflow.add_edge("intake", "affordability_check")

    workflow.add_edge("credit_check", "aggregate")
    workflow.add_edge("affordability_check", "aggregate")

    workflow.add_conditional_edges(
        "aggregate",
        route_decision,
        {
            "approve": "approve",
            "review": "review",
            "reject": "reject",
        },
    )

    workflow.add_edge("approve", "explanation")
    workflow.add_edge("review", "explanation")
    workflow.add_edge("reject", "explanation")

    workflow.add_edge("explanation", END)

    return workflow.compile(checkpointer=checkpointer)
