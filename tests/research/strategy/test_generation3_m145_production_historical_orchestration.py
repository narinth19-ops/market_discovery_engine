from pathlib import Path
import importlib
import inspect

RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)


def _module():
    return importlib.import_module(
        "src.research.strategy."
        "generation3_m145_authorized_historical_invocation"
    )


def test_orchestration_entrypoint_exists() -> None:
    m = _module()

    assert hasattr(
        m,
        "orchestrate_generation3_m145_historical_evaluation_once",
    )


def test_orchestration_accepts_no_scientific_overrides() -> None:
    m = _module()

    fn = m.orchestrate_generation3_m145_historical_evaluation_once
    signature = inspect.signature(fn)

    assert tuple(signature.parameters) == ()


def test_orchestration_requires_exact_frozen_production_ingress() -> None:
    m = _module()

    assert (
        m.GENERATION3_PRODUCTION_RUNTIME_INGRESS_REQUIRED
        is True
    )
    assert (
        m.GENERATION3_PRODUCTION_RUNTIME_INPUT_MUTATION_ALLOWED
        is False
    )


def test_orchestration_preserves_exact_family() -> None:
    m = _module()

    assert m.GENERATION3_QUALIFIED_DIRECTION == "SHORT"
    assert m.GENERATION3_QUALIFIED_HYPOTHESIS_COUNT == 5


def test_orchestration_requires_all_six_cost_scenarios() -> None:
    m = _module()

    assert m.GENERATION3_EXECUTE_ALL_COST_SCENARIOS is True
    assert m.GENERATION3_AUTHORIZED_COST_SCENARIOS == (
        "S00_EXPLICIT_ZERO",
        "S01_SPREAD",
        "S02_COMMISSION",
        "S03_SLIPPAGE",
        "S04_FINANCING",
        "S05_JOINT",
    )


def test_orchestration_requires_deterministic_result_payload() -> None:
    m = _module()

    assert (
        m.GENERATION3_DETERMINISTIC_RESULT_PAYLOAD_REQUIRED
        is True
    )
    assert (
        m.GENERATION3_RESULT_IDENTITY_REQUIRED_BEFORE_PUBLICATION
        is True
    )


def test_orchestration_requires_exclusive_create() -> None:
    m = _module()

    assert m.GENERATION3_RESULT_EXCLUSIVE_CREATE_REQUIRED is True
    assert m.GENERATION3_RESULT_OVERWRITE_ALLOWED is False


def test_orchestration_is_one_shot_non_reusable() -> None:
    m = _module()

    assert m.GENERATION3_ONE_SHOT_EXECUTION_REQUIRED is True
    assert (
        m.GENERATION3_AUTHORIZATION_REUSABLE_AFTER_INVOCATION
        is False
    )


def test_orchestration_requires_m145_authority() -> None:
    m = _module()

    assert (
        m.GENERATION3_POST_M144_FRESH_HISTORICAL_RUNTIME_EXECUTION_AUTHORIZATION_IDENTITY
        == "sha256:94cfff15f5ae5a2edd347302aaa039d7"
           "cef0b5c14bd4e1f4006c8601bbb04703"
    )


def test_orchestration_does_not_run_on_import() -> None:
    _module()

    assert not RESULT.exists()


def test_historical_result_remains_absent_at_red_boundary() -> None:
    assert not RESULT.exists()
