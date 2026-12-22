
from typing import TypedDict, Annotated
import operator


class LoanState(TypedDict, total=False):
    application: dict
    applicant_name: str
    credit_score: int
    monthly_income: float
    monthly_debt: float
    requested_amount: float

    findings: Annotated[list[str], operator.add]

    dti_ratio: float
    risk_score: int
    risk_summary: str

    decision: str
    rationale: str

