from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "134-generation-3-corrected-runtime-implementation-identity-freeze.json"
)

RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

M118 = (
    "sha256:323aac72cacab9c6545b93701faafcc8"
    "dabd180fc343df6bd37c43a620516dfb"
)
M121 = (
    "sha256:d79af069c2202e7e902d6716151ad44f"
    "798628b654e9268608015ee395370348"
)
M127 = (
    "sha256:89f843247c2599021c0a992ed7976f6b"
    "da634c6a965055d934950278457d5193"
)
M129 = (
    "sha256:3aae3e5680d2beac2f378188cb49fa8b"
    "dd667cc570cdfb52e23db3c9a0bcc011"
)
M132 = (
    "sha256:18aa16fae464463d20c1959f4802ae37"
    "aee4466c30d4b90b75c85280649a32ae"
)

EXECUTION_CONTRACT_SHA = (
    "sha256:c96c67a47cc81037c3602c8b68083c34"
    "6a6bc4aa1bfec226b20dc35b29a8815c"
)
EVALUATOR_SHA = (
    "sha256:46ac413e8e5b85e5b44dea2b94bdfc7"
    "b6b36fff09cbe2f952fa7f30c594846a4"
)
RUNNER_SHA = (
    "sha256:6f67190b325c8b0f6a84d1b84cfa376"
    "e3667b14968ea620544fe4d83566b9744"
)


def _load() -> dict:
    return json.loads(PATH.read_text())


def _identity(document: dict) -> str:
    material = dict(document)
    material.pop(
        "corrected_runtime_implementation_identity_freeze_identity"
    )
    encoded = json.dumps(
        material,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + sha256(encoded).hexdigest()


def test_artifact_exists() -> None:
    assert PATH.exists()


def test_identity_is_canonical_and_self_consistent() -> None:
    d = _load()
    assert (
        d["corrected_runtime_implementation_identity_freeze_identity"]
        == _identity(d)
    )


def test_exact_committed_implementation_identities_are_frozen() -> None:
    d = _load()

    assert d["execution_contract_implementation_identity"] == EXECUTION_CONTRACT_SHA
    assert d["fixed_hypothesis_backtest_implementation_identity"] == EVALUATOR_SHA
    assert d["historical_evaluation_runner_implementation_identity"] == RUNNER_SHA


def test_current_scientific_lineage_is_bound() -> None:
    d = _load()

    assert d["source_m118_identity"] == M118
    assert d["source_m121_identity"] == M121
    assert d["source_m127_identity"] == M127
    assert d["source_m129_identity"] == M129
    assert d["source_m132_identity"] == M132


def test_direction_qualified_family_is_exact() -> None:
    d = _load()

    assert d["strategy_scope"] == "DIRECTION_QUALIFIED_GENERATION3_FAMILY"
    assert d["qualified_direction"] == "SHORT"
    assert d["qualified_hypothesis_count"] == 5


def test_corrected_execution_semantics_are_preserved() -> None:
    d = _load()

    assert (
        d["entry_timing"]
        == "EXACT_T_PLUS_ONE_CANONICAL_SOURCE_INTERVAL_OPEN"
    )
    assert d["atr_authority"] == "CONDITION_BAR_ATR14"
    assert d["take_profit_atr14_multiple"] == 1.25
    assert d["stop_loss_atr14_multiple"] == 0.90
    assert d["timeout_maximum_holding_horizon"] == 10
    assert d["timeout_unit"] == "bars"
    assert (
        d["ambiguous_same_bar_barrier_treatment"]
        == "EXCLUDE_EXPLICITLY"
    )


def test_existing_non_barrier_authorities_are_preserved() -> None:
    d = _load()

    assert d["position_sizing_magnitude"] == "0.001"
    assert d["authorized_cost_scenarios"] == [
        "S00_EXPLICIT_ZERO",
        "S01_SPREAD",
        "S02_COMMISSION",
        "S03_SLIPPAGE",
        "S04_FINANCING",
        "S05_JOINT",
    ]


def test_old_runtime_lineage_is_explicitly_non_reusable() -> None:
    d = _load()

    assert d["old_m76_reusable"] is False
    assert d["old_m77_reusable"] is False
    assert d["old_m78_reusable"] is False
    assert d["old_authorized_launcher_reusable"] is False


def test_identity_freeze_does_not_authorize_execution() -> None:
    d = _load()

    assert d["runtime_invocation_authorized"] is False
    assert d["historical_result_materialization_authorized"] is False
    assert d["runner_result_write_allowed"] is False
    assert d["live_execution_authorized"] is False


def test_no_parameter_mutation_or_optimization_is_allowed() -> None:
    d = _load()

    assert d["runtime_input_mutation_allowed"] is False
    assert d["direction_mutation_allowed"] is False
    assert d["hypothesis_family_mutation_allowed"] is False
    assert d["parameter_search_allowed"] is False
    assert d["optimization_authorized"] is False


def test_historical_result_remains_absent() -> None:
    assert not RESULT.exists()


def test_terminal_disposition() -> None:
    d = _load()

    assert d["terminal_disposition"] == (
        "GENERATION3_CORRECTED_RUNTIME_IMPLEMENTATION_IDENTITIES_FROZEN_"
        "FRESH_INPUT_RESULT_PREFLIGHT_REQUIRED_RUNTIME_INVOCATION_NOT_AUTHORIZED"
    )
