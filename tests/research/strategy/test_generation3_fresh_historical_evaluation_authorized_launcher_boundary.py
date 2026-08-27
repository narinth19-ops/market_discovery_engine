from pathlib import Path
import importlib.util
import json


ROOT = Path(".")

LAUNCHER = Path(
    "src/research/strategy/"
    "generation3_historical_evaluation_authorized_launcher.py"
)

RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

M134_PATH = Path(
    "docs/strategy-research/generation-3/"
    "134-generation-3-corrected-runtime-implementation-identity-freeze.json"
)
M135_PATH = Path(
    "docs/strategy-research/generation-3/"
    "135-generation-3-fresh-runtime-input-and-result-destination-preflight.json"
)
M138_PATH = Path(
    "docs/strategy-research/generation-3/"
    "138-generation-3-corrected-historical-result-materializer-implementation-identity-freeze.json"
)
M139_PATH = Path(
    "docs/strategy-research/generation-3/"
    "139-generation-3-fresh-historical-runtime-execution-authorization.json"
)

M134 = "sha256:27ac249804b461707bef5040896a0d34e4aa81d2a978bfea98a2ba42d65fc007"
M135 = "sha256:0747efac0715b30f4d05c8e2d63ccdba837c2689ae66ba0c18192bf18fe57ee1"
M138 = "sha256:b9319cb9787416ef6d588ce37a1282d9bbfbc1d04cc8e14b98004c8045f2d078"
M139 = "sha256:793358790e58db93abcbf76e5a26ef4886dfe63237d298f3a795b6dc877f4f91"

STALE_M76 = (
    "sha256:f60e1b5f8d236aea424e42fcd5246235f6724d4354f45f23480b58da20eb93b1"
)
STALE_M77 = (
    "sha256:20de2f76dad62794afa6023e535b64a983098d1ea22e982802a94c115680169c"
)
STALE_M78 = (
    "sha256:71f86f0e6fbb585dfaaeb24a338bfa6e432f9b669978c694c87941580cb7bf52"
)


def _load_module():
    assert LAUNCHER.exists()

    spec = importlib.util.spec_from_file_location(
        "generation3_historical_evaluation_authorized_launcher",
        LAUNCHER,
    )
    assert spec is not None
    assert spec.loader is not None

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text())


def test_current_authority_files_exist_and_are_exact() -> None:
    m134 = _load_json(M134_PATH)
    m135 = _load_json(M135_PATH)
    m138 = _load_json(M138_PATH)
    m139 = _load_json(M139_PATH)

    assert (
        m134[
            "corrected_runtime_implementation_identity_freeze_identity"
        ]
        == M134
    )
    assert (
        m135[
            "fresh_runtime_input_and_result_destination_preflight_identity"
        ]
        == M135
    )
    assert (
        m138[
            "corrected_historical_result_materializer_implementation_identity_freeze_identity"
        ]
        == M138
    )
    assert (
        m139[
            "fresh_historical_runtime_execution_authorization_identity"
        ]
        == M139
    )


def test_launcher_binds_exact_m134_runtime_freeze() -> None:
    m = _load_module()

    assert (
        m.GENERATION3_CORRECTED_RUNTIME_IMPLEMENTATION_IDENTITY_FREEZE_IDENTITY
        == M134
    )


def test_launcher_binds_exact_m135_input_result_preflight() -> None:
    m = _load_module()

    assert (
        m.GENERATION3_FRESH_RUNTIME_INPUT_AND_RESULT_DESTINATION_PREFLIGHT_IDENTITY
        == M135
    )


def test_launcher_binds_exact_m138_materializer_freeze() -> None:
    m = _load_module()

    assert (
        m.GENERATION3_CORRECTED_HISTORICAL_RESULT_MATERIALIZER_IDENTITY_FREEZE_IDENTITY
        == M138
    )


def test_launcher_binds_exact_m139_execution_authority() -> None:
    m = _load_module()

    assert (
        m.GENERATION3_FRESH_HISTORICAL_RUNTIME_EXECUTION_AUTHORIZATION_IDENTITY
        == M139
    )


def test_launcher_does_not_bind_stale_m76_m77_m78() -> None:
    m = _load_module()

    values = {
        value
        for value in vars(m).values()
        if isinstance(value, str)
    }

    assert STALE_M76 not in values
    assert STALE_M77 not in values
    assert STALE_M78 not in values


def test_launcher_uses_direction_qualified_family() -> None:
    m = _load_module()

    assert (
        m.GENERATION3_AUTHORIZED_STRATEGY_SCOPE
        == "DIRECTION_QUALIFIED_GENERATION3_FAMILY"
    )
    assert m.GENERATION3_QUALIFIED_DIRECTION == "SHORT"
    assert m.GENERATION3_QUALIFIED_HYPOTHESIS_COUNT == 5


def test_launcher_binds_exact_entry_semantics() -> None:
    m = _load_module()

    assert (
        m.GENERATION3_ENTRY_TIMESTAMP_SEMANTICS
        == "EXACT_T_PLUS_ONE_CANONICAL_SOURCE_INTERVAL"
    )
    assert (
        m.GENERATION3_ENTRY_PRICE_SEMANTICS
        == "OPEN_OF_EXACT_FROZEN_ENTRY_INTERVAL"
    )


def test_launcher_binds_exact_tp_sl_semantics() -> None:
    m = _load_module()

    assert m.GENERATION3_TAKE_PROFIT_ATR14_MULTIPLE == 1.25
    assert m.GENERATION3_STOP_LOSS_ATR14_MULTIPLE == 0.90
    assert (
        m.GENERATION3_AMBIGUOUS_SAME_BAR_BARRIER_TREATMENT
        == "EXCLUDE_EXPLICITLY"
    )


def test_launcher_binds_timeout_sizing_and_cost_scenarios() -> None:
    m = _load_module()

    assert m.GENERATION3_TIMEOUT_MAXIMUM_HOLDING_HORIZON == 10
    assert m.GENERATION3_TIMEOUT_UNIT == "bars"
    assert m.GENERATION3_POSITION_SIZING_MAGNITUDE == "0.001"

    assert m.GENERATION3_AUTHORIZED_COST_SCENARIOS == (
        "S00_EXPLICIT_ZERO",
        "S01_SPREAD",
        "S02_COMMISSION",
        "S03_SLIPPAGE",
        "S04_FINANCING",
        "S05_JOINT",
    )


def test_launcher_requires_one_shot_non_reusable_execution() -> None:
    m = _load_module()

    assert m.GENERATION3_ONE_SHOT_EXECUTION_REQUIRED is True
    assert m.GENERATION3_AUTHORIZATION_REUSABLE_AFTER_INVOCATION is False
    assert m.GENERATION3_RESULT_OVERWRITE_ALLOWED is False


def test_launcher_cannot_mutate_or_optimize() -> None:
    m = _load_module()

    assert m.GENERATION3_OPTIMIZATION_AUTHORIZED is False
    assert m.GENERATION3_PARAMETER_SEARCH_ALLOWED is False
    assert m.GENERATION3_RUNTIME_INPUT_MUTATION_ALLOWED is False
    assert m.GENERATION3_SCIENTIFIC_PARAMETER_MUTATION_ALLOWED is False


def test_launcher_does_not_authorize_live_or_broker_specific_execution() -> None:
    m = _load_module()

    assert m.GENERATION3_BROKER_SELECTION_ALLOWED is False
    assert m.GENERATION3_LIVE_EXECUTION_AUTHORIZED is False


def test_launcher_verifier_is_available() -> None:
    m = _load_module()

    assert hasattr(
        m,
        "verify_generation3_authorized_launcher_authority",
    )


def test_launcher_invocation_entrypoint_exists_but_preflight_creates_no_result() -> None:
    m = _load_module()

    assert hasattr(
        m,
        "invoke_generation3_historical_evaluation_once",
    )
    assert not RESULT.exists()


def test_historical_result_remains_absent() -> None:
    assert not RESULT.exists()
