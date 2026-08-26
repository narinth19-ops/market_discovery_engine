"""Post-production Generation-2C scientific assessment boundary."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json


GENERATION2C_PRODUCTION_ARTIFACT_SHA256 = (
    "ff0ffc819df7ce67d6a8189e5251f1a25c0a88f9469205b694ceafc2ac771f91"
)

GENERATION2C_SEMANTIC_RESULT_IDENTITY = (
    "sha256:763af9716481da2ae5627008fb82fedefd005036edf4cbb2e971af2eca254ff3"
)

GENERATION2C_OPERATIONAL_FEASIBILITY_DISPOSITION = "UNDETERMINED"

GENERATION2C_DECISION_CONTRACT_GAP_REASON = (
    "NO_PROSPECTIVE_OPERATIONAL_FEASIBILITY_CRITERION"
)

GENERATION2C_INTERPRETATION_CLASSES = (
    "DESCRIPTIVE_FACT",
    "SCIENTIFICALLY_SUPPORTED_INTERPRETATION",
    "ENGINEERING_OR_PORTFOLIO_IMPLICATION",
    "CANNOT_YET_CONCLUDE",
)


@dataclass(frozen=True)
class Generation2CPortfolioFeasibilityScientificAssessment:
    """Immutable interpretation of the frozen Generation-2C result."""

    production_artifact_sha256: str
    semantic_result_identity: str
    operational_feasibility_disposition: str
    decision_contract_gap: bool
    decision_contract_gap_reason: str
    interpretation_classes: tuple[str, ...]
    portfolio_interaction_evidence_present: bool
    portfolio_level_coordination_question_required: bool


def assess_generation2c_portfolio_feasibility(
    *,
    production_artifact_bytes: bytes,
) -> Generation2CPortfolioFeasibilityScientificAssessment:
    """Verify exact production evidence before scientific interpretation."""

    observed_sha256 = hashlib.sha256(
        production_artifact_bytes
    ).hexdigest()

    if observed_sha256 != GENERATION2C_PRODUCTION_ARTIFACT_SHA256:
        raise ValueError(
            "Generation-2C production artifact SHA-256 mismatch"
        )

    try:
        production_document = json.loads(
            production_artifact_bytes.decode("utf-8")
        )
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(
            "Generation-2C production artifact JSON invalid"
        ) from exc

    semantic_result_identity = production_document.get(
        "semantic_result_identity"
    )

    semantic_preimage = json.dumps(
        production_document["result"],
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

    recomputed_semantic_result_identity = (
        "sha256:"
        + hashlib.sha256(semantic_preimage).hexdigest()
    )

    if (
        recomputed_semantic_result_identity
        != semantic_result_identity
    ):
        raise ValueError(
            "Generation-2C semantic result identity mismatch"
        )

    if (
        recomputed_semantic_result_identity
        != GENERATION2C_SEMANTIC_RESULT_IDENTITY
    ):
        raise ValueError(
            "Generation-2C semantic result identity mismatch"
        )

    return Generation2CPortfolioFeasibilityScientificAssessment(
        production_artifact_sha256=observed_sha256,
        semantic_result_identity=GENERATION2C_SEMANTIC_RESULT_IDENTITY,
        operational_feasibility_disposition=(
            GENERATION2C_OPERATIONAL_FEASIBILITY_DISPOSITION
        ),
        decision_contract_gap=True,
        decision_contract_gap_reason=(
            GENERATION2C_DECISION_CONTRACT_GAP_REASON
        ),
        interpretation_classes=GENERATION2C_INTERPRETATION_CLASSES,
        portfolio_interaction_evidence_present=True,
        portfolio_level_coordination_question_required=True,
    )
