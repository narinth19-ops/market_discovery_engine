import importlib
import inspect
from pathlib import Path


RESULT_PATH = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

M145_IDENTITY = (
    "sha256:"
    "94cfff15f5ae5a2edd347302aaa039d7cef0b5c14bd4e1f4006c8601bbb04703"
)

M150_COMMIT = "f5b96b6a7bc00383210cf32d8c14354b8afe48bf"


def _module():
    return importlib.import_module(
        "src.research.strategy."
        "generation3_m151_one_shot_execution_publication_contract"
    )


def test_m151_contract_is_post_m150_and_exactly_m145_bound() -> None:
    m = _module()

    assert m.GENERATION3_M151_PREDECESSOR_M150_COMMIT == M150_COMMIT
    assert m.GENERATION3_M151_M145_AUTHORIZATION_IDENTITY == M145_IDENTITY

    assert m.GENERATION3_M151_AUTHORIZATION_ONE_SHOT is True
    assert (
        m.GENERATION3_M151_AUTHORIZATION_REUSABLE_AFTER_INVOCATION
        is False
    )
    assert m.GENERATION3_M151_RESULT_OVERWRITE_ALLOWED is False


def test_m151_contract_freezes_execution_publication_order() -> None:
    m = _module()

    assert m.GENERATION3_M151_EXECUTION_PUBLICATION_STEPS == (
        "VERIFY_M145_UNCONSUMED",
        "VERIFY_RESULT_ABSENT",
        "LOAD_EXACT_M149_PRODUCTION_INPUTS",
        "BUILD_EXACT_M150_HISTORICAL_RESULT_PAYLOAD",
        "VALIDATE_RESULT_IDENTITY",
        "EXCLUSIVE_CREATE_RESULT",
        "MARK_M145_CONSUMED_AFTER_SUCCESSFUL_PUBLICATION",
    )


def test_m151_failure_before_publication_cannot_consume_authority() -> None:
    m = _module()

    assert (
        m.GENERATION3_M151_CONSUME_AUTHORITY_BEFORE_PUBLICATION_ALLOWED
        is False
    )
    assert (
        m.GENERATION3_M151_CONSUME_AUTHORITY_AFTER_FAILED_PUBLICATION_ALLOWED
        is False
    )
    assert (
        m.GENERATION3_M151_CONSUME_AUTHORITY_ONLY_AFTER_SUCCESSFUL_PUBLICATION
        is True
    )


def test_m151_contract_exposes_no_scientific_override_surface() -> None:
    m = _module()

    assert tuple(
        inspect.signature(
            m.verify_generation3_m151_execution_publication_contract
        ).parameters
    ) == ()

    assert not hasattr(
        m,
        "execute_generation3_m151_historical_evaluation_once",
    )
    assert not hasattr(
        m,
        "publish_generation3_m151_historical_evaluation_result",
    )


def test_m151_contract_import_is_side_effect_free() -> None:
    _module()
    assert not RESULT_PATH.exists()
