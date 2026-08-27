from __future__ import annotations

import hashlib
import json
from pathlib import Path

ARTIFACT = Path(
    "docs/strategy-research/generation-3/"
    "118-generation-3-direction-qualified-strategy-family-boundary.json"
)

M117 = (
    "sha256:484496142ac0f93ef4e04956d0a814a82bc1a1b182667040d69939d24b6a4baa"
)

RESULT_IDENTITY = (
    "sha256:a85ba31887bf3596860384b07751b5ada004c7d65632ea06b22977efc42497d2"
)

QUALIFIED = [
    "G3_DESIGN_02_V1",
    "G3_DESIGN_04_V1",
    "G3_DESIGN_07_V1",
    "G3_DESIGN_08_V1",
    "G3_DESIGN_10_V1",
]

EXCLUDED = [
    "G3_DESIGN_01_V1",
    "G3_DESIGN_03_V1",
    "G3_DESIGN_05_V1",
    "G3_DESIGN_06_V1",
    "G3_DESIGN_09_V1",
    "G3_DESIGN_11_V1",
]

HISTORICAL = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)


def _load() -> dict:
    assert ARTIFACT.exists(), ARTIFACT
    return json.loads(ARTIFACT.read_text())


def _identity(d: dict) -> str:
    payload = dict(d)
    payload.pop("direction_qualified_strategy_family_boundary_identity")

    encoded = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()

    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_m118_exists_and_identity_recomputes() -> None:
    d = _load()
    assert (
        d["direction_qualified_strategy_family_boundary_identity"]
        == _identity(d)
    )


def test_m117_and_direction_result_are_bound_exactly() -> None:
    d = _load()

    assert d["source_m117_identity"] == M117
    assert d["direction_discovery_result_identity"] == RESULT_IDENTITY


def test_only_short_hypotheses_are_qualified() -> None:
    d = _load()

    assert d["qualified_direction"] == "SHORT"
    assert d["qualified_hypothesis_count"] == 5
    assert d["qualified_hypothesis_ids"] == QUALIFIED


def test_unresolved_hypotheses_are_excluded_from_progression() -> None:
    d = _load()

    assert d["excluded_unresolved_count"] == 6
    assert d["excluded_unresolved_hypothesis_ids"] == EXCLUDED

    assert d["unresolved_rescue_authorized"] is False
    assert d["unresolved_direction_assignment_authorized"] is False


def test_direction_is_immutable_for_qualified_family() -> None:
    d = _load()

    assert d["direction_retry_authorized"] is False
    assert d["direction_flip_authorized"] is False
    assert d["opposite_direction_test_authorized"] is False

    assert d["qualified_direction_mutable"] is False


def test_no_profitability_selection_or_strategy_optimization_is_authorized() -> None:
    d = _load()

    assert d["profitability_ranking_authorized"] is False
    assert d["historical_pnl_selection_authorized"] is False
    assert d["tp_sl_optimization_authorized"] is False
    assert d["timeout_optimization_authorized"] is False
    assert d["cost_optimization_authorized"] is False


def test_historical_evaluation_is_not_authorized_by_m118() -> None:
    d = _load()

    assert d["historical_evaluation_authorized"] is False
    assert d["strategy_runtime_invocation_authorized"] is False
    assert not HISTORICAL.exists()


def test_claim_boundary_is_preserved() -> None:
    d = _load()

    assert d["claim_boundary"] == (
        "HISTORICAL_DIRECTION_DISCOVERY_CALIBRATION_NOT_INDEPENDENT_VALIDATION"
    )

    assert d["prospective_validation_required"] is True
    assert d["independent_validation_claim_authorized"] is False


def test_terminal_disposition() -> None:
    d = _load()

    assert (
        d["terminal_disposition"]
        == "GENERATION3_DIRECTION_QUALIFIED_STRATEGY_FAMILY_FROZEN_5_SHORT_HYPOTHESES_EXECUTION_SEMANTICS_BOUNDARY_REQUIRED"
    )
