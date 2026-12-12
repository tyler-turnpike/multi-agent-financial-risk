import operator
from typing import TypedDict, Literal, Annotated


class Evidence(TypedDict):
    id: str                               # "Q1", "QL3"
    source: Literal["quant", "qualitative"]
    statement: str
    severity: Literal["info", "warn", "critical"]


class DebateTurn(TypedDict):
    round: int
    agent: Literal["bull", "bear"]
    argument: str
    cited_ids: list[str]


class RiskAssessmentState(TypedDict):
    company: str
    financials: dict
    quant_findings: dict
    qualitative_findings: dict
    evidence_pool: list[Evidence]                              # set once by gather_node
    debate_history: Annotated[list[DebateTurn], operator.add] # bull/bear append turns
    debate_round: int
    max_rounds: int
    converged: bool
    final_rating: str   # Low | Moderate | Elevated | High
    rationale: str
