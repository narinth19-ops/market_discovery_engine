"""Generation-2C portfolio-feasibility scientific assessment contract tests."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]

PRODUCTION_RESULT_PATH = (
    REPOSITORY_ROOT
    / "results"
    / "strategy_research"
    / "generation_2c"
    / "portfolio_feasibility_result.json"
)

EXPECTED_PRODUCTION_ARTIFACT_SHA256 = (
    "ff0ffc819df7ce67d6a8189e5251f1a25c0a88f9469205b694ceafc2ac771f91"
)

EXPECTED_SEMANTIC_RESULT_IDENTITY = (
    "sha256:763af9716481da2ae5627008fb82fedefd005036edf4cbb2e971af2eca254ff3"
)

EXPECTED_OPERATIONAL_FEASIBILITY_DISPOSITION = "UNDETERMINED"

EXPECTED_DECISION_GAP_REASON = (
    "NO_PROSPECTIVE_OPERATIONAL_FEASIBILITY_CRITERION"
)

EXPECTED_INTERPRETATION_CLASSES = (
    "DESCRIPTIVE_FACT",
    "SCIENTIFICALLY_SUPPORTED_INTERPRETATION",
    "ENGINEERING_OR_PORTFOLIO_IMPLICATION",
    "CANNOT_YET_CONCLUDE",
)


def _canonical_production_bytes() -> bytes:
    raw = PRODUCTION_RESULT_PATH.read_bytes()

    assert hashlib.sha256(raw).hexdigest() == (
        EXPECTED_PRODUCTION_ARTIFACT_SHA256
    )

    document = json.loads(raw.decode("utf-8"))

    assert document["semantic_result_identity"] == (
        EXPECTED_SEMANTIC_RESULT_IDENTITY
    )

    return raw


def test_scientific_assessment_module_exists() -> None:
    from src.research.strategy import (
        generation2c_portfolio_feasibility_scientific_assessment as module,
    )

    assert module is not None


def test_scientific_assessment_binds_exact_immutable_production_bytes() -> None:
    from src.research.strategy.generation2c_portfolio_feasibility_scientific_assessment import (
        assess_generation2c_portfolio_feasibility,
    )

    assessment = assess_generation2c_portfolio_feasibility(
        production_artifact_bytes=_canonical_production_bytes(),
    )

    assert assessment.production_artifact_sha256 == (
        EXPECTED_PRODUCTION_ARTIFACT_SHA256
    )
    assert assessment.semantic_result_identity == (
        EXPECTED_SEMANTIC_RESULT_IDENTITY
    )


def test_scientific_assessment_preserves_decision_contract_gap() -> None:
    from src.research.strategy.generation2c_portfolio_feasibility_scientific_assessment import (
        assess_generation2c_portfolio_feasibility,
    )

    assessment = assess_generation2c_portfolio_feasibility(
        production_artifact_bytes=_canonical_production_bytes(),
    )

    assert assessment.operational_feasibility_disposition == (
        EXPECTED_OPERATIONAL_FEASIBILITY_DISPOSITION
    )
    assert assessment.decision_contract_gap is True
    assert assessment.decision_contract_gap_reason == (
        EXPECTED_DECISION_GAP_REASON
    )


def test_scientific_assessment_exposes_exact_interpretation_classes() -> None:
    from src.research.strategy.generation2c_portfolio_feasibility_scientific_assessment import (
        assess_generation2c_portfolio_feasibility,
    )

    assessment = assess_generation2c_portfolio_feasibility(
        production_artifact_bytes=_canonical_production_bytes(),
    )

    assert assessment.interpretation_classes == (
        EXPECTED_INTERPRETATION_CLASSES
    )


def test_scientific_assessment_requires_portfolio_coordination_question() -> None:
    from src.research.strategy.generation2c_portfolio_feasibility_scientific_assessment import (
        assess_generation2c_portfolio_feasibility,
    )

    assessment = assess_generation2c_portfolio_feasibility(
        production_artifact_bytes=_canonical_production_bytes(),
    )

    assert assessment.portfolio_interaction_evidence_present is True
    assert assessment.portfolio_level_coordination_question_required is True


@pytest.mark.parametrize(
    "field_name",
    (
        "maximum_active_strategy_cap",
        "summed_position_multiplier_cap",
        "simultaneous_full_atr_risk_cap",
        "maximum_episode_duration_cap",
        "pairwise_overlap_rejection_threshold",
        "strategy_exclusions",
        "portfolio_weights",
        "leverage_cap",
        "capital_allocation_rule",
    ),
)
def test_scientific_assessment_does_not_select_post_result_constraints(
    field_name: str,
) -> None:
    from src.research.strategy.generation2c_portfolio_feasibility_scientific_assessment import (
        assess_generation2c_portfolio_feasibility,
    )

    assessment = assess_generation2c_portfolio_feasibility(
        production_artifact_bytes=_canonical_production_bytes(),
    )

    assert not hasattr(assessment, field_name)


def test_scientific_assessment_rejects_noncanonical_artifact_bytes() -> None:
    from src.research.strategy.generation2c_portfolio_feasibility_scientific_assessment import (
        assess_generation2c_portfolio_feasibility,
    )

    canonical = _canonical_production_bytes()
    document = json.loads(canonical.decode("utf-8"))

    document["semantic_result_identity"] = EXPECTED_SEMANTIC_RESULT_IDENTITY
    document["result"] = {
        "result_version": 1,
        "strategy_hypothesis_ids": [],
    }

    spoof = json.dumps(
        document,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

    assert hashlib.sha256(spoof).hexdigest() != (
        EXPECTED_PRODUCTION_ARTIFACT_SHA256
    )

    with pytest.raises(
        ValueError,
        match="Generation-2C production artifact SHA-256 mismatch",
    ):
        assess_generation2c_portfolio_feasibility(
            production_artifact_bytes=spoof,
        )


def test_scientific_assessment_rejects_minimal_identity_spoof() -> None:
    from src.research.strategy.generation2c_portfolio_feasibility_scientific_assessment import (
        assess_generation2c_portfolio_feasibility,
    )

    spoof = json.dumps(
        {
            "semantic_result_identity": EXPECTED_SEMANTIC_RESULT_IDENTITY,
        },
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    with pytest.raises(
        ValueError,
        match="Generation-2C production artifact SHA-256 mismatch",
    ):
        assess_generation2c_portfolio_feasibility(
            production_artifact_bytes=spoof,
        )


def test_scientific_assessment_rejects_invalid_json_bytes_before_interpretation() -> None:
    from src.research.strategy.generation2c_portfolio_feasibility_scientific_assessment import (
        assess_generation2c_portfolio_feasibility,
    )

    with pytest.raises(
        ValueError,
        match="Generation-2C production artifact SHA-256 mismatch",
    ):
        assess_generation2c_portfolio_feasibility(
            production_artifact_bytes=b"not canonical Generation-2C JSON",
        )


def test_scientific_assessment_api_does_not_accept_caller_supplied_sha_or_document() -> None:
    from src.research.strategy.generation2c_portfolio_feasibility_scientific_assessment import (
        assess_generation2c_portfolio_feasibility,
    )

    with pytest.raises(TypeError):
        assess_generation2c_portfolio_feasibility(
            production_document={
                "semantic_result_identity": EXPECTED_SEMANTIC_RESULT_IDENTITY,
            },
            production_artifact_sha256=EXPECTED_PRODUCTION_ARTIFACT_SHA256,
        )

def test_scientific_assessment_recomputes_semantic_identity_from_result_payload(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from src.research.strategy import (
        generation2c_portfolio_feasibility_scientific_assessment as module,
    )

    raw = _canonical_production_bytes()

    real_sha256 = hashlib.sha256
    observed_payloads: list[bytes] = []

    class RecordingDigest:
        def __init__(self, payload: bytes) -> None:
            self._payload = payload
            self._digest = real_sha256(payload)

        def hexdigest(self) -> str:
            observed_payloads.append(self._payload)
            return self._digest.hexdigest()

    monkeypatch.setattr(
        module.hashlib,
        "sha256",
        RecordingDigest,
    )

    assessment = module.assess_generation2c_portfolio_feasibility(
        production_artifact_bytes=raw,
    )

    document = json.loads(raw.decode("utf-8"))

    expected_semantic_preimage = json.dumps(
        document["result"],
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

    assert raw in observed_payloads
    assert expected_semantic_preimage in observed_payloads
    assert assessment.semantic_result_identity == (
        EXPECTED_SEMANTIC_RESULT_IDENTITY
    )
