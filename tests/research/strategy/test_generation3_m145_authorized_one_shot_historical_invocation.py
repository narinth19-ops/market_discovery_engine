from pathlib import Path
import importlib

import pytest


RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

M145 = (
    "sha256:"
    "94cfff15f5ae5a2edd347302aaa039d7"
    "cef0b5c14bd4e1f4006c8601bbb04703"
)

EXPECTED_SCENARIOS = (
    "S00_EXPLICIT_ZERO",
    "S01_SPREAD",
    "S02_COMMISSION",
    "S03_SLIPPAGE",
    "S04_FINANCING",
    "S05_JOINT",
)


def _module():
    return importlib.import_module(
        "src.research.strategy."
        "generation3_m145_authorized_historical_invocation"
    )


def test_launcher_binds_exact_post_m144_m145_authority() -> None:
    m = _module()

    assert (
        m.GENERATION3_POST_M144_FRESH_HISTORICAL_RUNTIME_EXECUTION_AUTHORIZATION_IDENTITY
        == M145
    )


def test_launcher_exposes_actual_one_shot_execution_entrypoint() -> None:
    m = _module()

    assert hasattr(
        m,
        "execute_generation3_m145_authorized_historical_evaluation_once",
    )


def test_actual_entrypoint_is_distinct_from_old_verification_only_boundary() -> None:
    m = _module()

    assert (
        m.execute_generation3_m145_authorized_historical_evaluation_once
        is not m.invoke_generation3_historical_evaluation_once
    )


def test_execution_uses_exact_direction_qualified_family() -> None:
    m = _module()

    assert m.GENERATION3_AUTHORIZED_STRATEGY_SCOPE == (
        "DIRECTION_QUALIFIED_GENERATION3_FAMILY"
    )
    assert m.GENERATION3_QUALIFIED_DIRECTION == "SHORT"
    assert m.GENERATION3_QUALIFIED_HYPOTHESIS_COUNT == 5


def test_execution_preserves_exact_scientific_contract() -> None:
    m = _module()

    assert m.GENERATION3_TAKE_PROFIT_ATR14_MULTIPLE == 1.25
    assert m.GENERATION3_STOP_LOSS_ATR14_MULTIPLE == 0.90
    assert m.GENERATION3_TIMEOUT_MAXIMUM_HOLDING_HORIZON == 10
    assert m.GENERATION3_POSITION_SIZING_MAGNITUDE == "0.001"

    assert (
        m.GENERATION3_AMBIGUOUS_SAME_BAR_BARRIER_TREATMENT
        == "EXCLUDE_EXPLICITLY"
    )


def test_execution_preserves_all_six_cost_scenarios() -> None:
    m = _module()

    assert m.GENERATION3_AUTHORIZED_COST_SCENARIOS == EXPECTED_SCENARIOS


def test_execution_requires_one_shot_non_reusable_authority() -> None:
    m = _module()

    assert m.GENERATION3_ONE_SHOT_EXECUTION_REQUIRED is True
    assert (
        m.GENERATION3_AUTHORIZATION_REUSABLE_AFTER_INVOCATION
        is False
    )
    assert m.GENERATION3_RESULT_OVERWRITE_ALLOWED is False


def test_actual_entrypoint_cannot_accept_scientific_overrides() -> None:
    m = _module()

    import inspect

    signature = inspect.signature(
        m.execute_generation3_m145_authorized_historical_evaluation_once
    )

    forbidden = {
        "direction",
        "take_profit",
        "take_profit_atr_multiple",
        "stop_loss",
        "stop_loss_atr_multiple",
        "timeout",
        "timeout_bars",
        "position_size",
        "position_sizing",
        "cost_scenarios",
        "hypothesis_ids",
    }

    assert forbidden.isdisjoint(signature.parameters)


def test_pre_execution_import_does_not_consume_m145() -> None:
    m = _module()

    assert (
        getattr(
            m,
            "GENERATION3_ACTUAL_INVOCATION_PERFORMED",
            False,
        )
        is False
    )


def test_red_phase_does_not_create_historical_result() -> None:
    assert not RESULT.exists()


def test_importing_actual_invocation_boundary_does_not_execute() -> None:
    _module()
    assert not RESULT.exists()
