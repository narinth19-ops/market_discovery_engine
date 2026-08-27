from __future__ import annotations

import hashlib
import json
from pathlib import Path

ARTIFACT = Path(
    "docs/strategy-research/generation-3/"
    "117-generation-3-direction-discovery-production-result-freeze.json"
)

RESULT = Path(
    "results/strategy_research/generation_3/"
    "direction_discovery_result.json"
)

HISTORICAL = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

M116 = (
    "sha256:1007deab97ce0dbb2b0bf6321fe899cb615573a34e83eac7aa89b87fa8dbdc9e"
)

RESULT_IDENTITY = (
    "sha256:a85ba31887bf3596860384b07751b5ada004c7d65632ea06b22977efc42497d2"
)

SHORT_IDS = {
    "G3_DESIGN_02_V1",
    "G3_DESIGN_04_V1",
    "G3_DESIGN_07_V1",
    "G3_DESIGN_08_V1",
    "G3_DESIGN_10_V1",
}


def _load() -> dict:
    assert ARTIFACT.exists(), ARTIFACT
    return json.loads(ARTIFACT.read_text())


def _identity(d: dict) -> str:
    payload = dict(d)
    payload.pop("direction_discovery_production_result_freeze_identity")

    encoded = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()

    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_m117_exists_and_identity_recomputes() -> None:
    d = _load()
    assert (
        d["direction_discovery_production_result_freeze_identity"]
        == _identity(d)
    )


def test_m116_one_shot_is_consumed_and_not_reusable() -> None:
    d = _load()

    assert d["source_m116_identity"] == M116
    assert d["source_m116_one_shot_consumed"] is True
    assert d["source_m116_reusable"] is False


def test_result_identity_is_exact_and_present() -> None:
    d = _load()

    assert RESULT.exists()

    result = json.loads(RESULT.read_text())

    assert (
        result["direction_discovery_result_identity"]
        == RESULT_IDENTITY
    )

    assert d["direction_discovery_result_identity"] == RESULT_IDENTITY


def test_family_result_is_complete() -> None:
    d = _load()

    assert d["hypothesis_count"] == 11
    assert d["supported_hypothesis_count"] == 11

    assert d["long_count"] == 0
    assert d["short_count"] == 5
    assert d["unresolved_count"] == 6


def test_short_family_is_frozen_exactly() -> None:
    d = _load()

    assert set(d["short_hypothesis_ids"]) == SHORT_IDS

    assert d["long_hypothesis_ids"] == []


def test_result_cannot_trigger_direction_retry_or_horizon_change() -> None:
    d = _load()

    assert d["direction_retry_authorized"] is False
    assert d["opposite_direction_retry_authorized"] is False
    assert d["horizon_change_authorized"] is False
    assert d["alternative_horizon_analysis_authorized"] is False


def test_claim_boundary_remains_historical_discovery_only() -> None:
    d = _load()

    assert d["claim_boundary"] == (
        "HISTORICAL_DIRECTION_DISCOVERY_CALIBRATION_NOT_INDEPENDENT_VALIDATION"
    )

    assert d["independent_validation_claim_authorized"] is False
    assert d["prospective_validation_required"] is True


def test_historical_strategy_evaluation_is_still_absent() -> None:
    d = _load()

    assert not HISTORICAL.exists()
    assert d["historical_evaluation_result_present"] is False


def test_terminal_disposition() -> None:
    d = _load()

    assert (
        d["terminal_disposition"]
        == "GENERATION3_DIRECTION_DISCOVERY_RESULT_FROZEN_5_SHORT_6_UNRESOLVED_PROSPECTIVE_VALIDATION_REQUIRED"
    )
