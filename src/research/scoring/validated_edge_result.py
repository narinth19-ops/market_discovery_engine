from dataclasses import dataclass
from enum import Enum


class ValidatedEdgeClassification(str, Enum):
    REJECTED = "rejected"
    INTERESTING = "interesting"
    VALIDATED_EDGE = "validated_edge"
    STRONG_EDGE = "strong_edge"


@dataclass(frozen=True)
class ValidatedEdgeResult:
    candidate_id: str

    statistical_score: float
    robustness_score: float
    economic_score: float
    reliability_score: float

    final_score: float

    classification: ValidatedEdgeClassification
