from __future__ import annotations

import hashlib
import json
from pathlib import Path


ARTIFACT = Path(
    "docs/strategy-research/generation-3/"
    "114-generation-3-direction-discovery-invocation-environment-failure-closure.json"
)

RESULT = Path(
    "results/strategy_research/generation_3/"
    "direction_discovery_result.json"
)

HISTORICAL = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

M113 = (
    "sha256:4c1cf968470ad386b615c35cd525705cb1cd3e5404daeac7f1fa078bc75ca260"
)


def _load() -> dict:
    assert ARTIFACT.exists(), ARTIFACT
    return json.loads(ARTIFACT.read_text())


def _identity(d: dict) -> str:
    payload = dict(d)
    payload.pop(
        "invocation_environment_failure_closure_identity"
    )

    encoded = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()

    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_m114_exists_and_identity_recomputes() -> None:
    d = _load()
    assert (
        d["invocation_environment_failure_closure_identity"]
        == _identity(d)
    )


def test_m113_one_shot_is_consumed() -> None:
    d = _load()
    assert d["source_m113_identity"] == M113
    assert d["source_m113_one_shot_consumed"] is True
    assert d["source_m113_reusable"] is False


def test_failure_is_classified_before_runtime_ingress() -> None:
    d = _load()
    assert d["production_exit_code"] == 1
    assert d["failure_class"] == "INVOCATION_ENVIRONMENT_IMPORT_DEFECT"
    assert d["failure_exception"] == (
        "ModuleNotFoundError: No module named 'src'"
    )
    assert d["failure_stage"] == "PYTHON_IMPORT_BEFORE_RUNTIME_INGRESS"


def test_bad_and_corrected_script_mode_semantics_are_proven() -> None:
    d = _load()
    assert d["failed_invocation_pythonpath"] == "src"
    assert d["failed_script_mode_import_exit"] == 1
    assert d["corrected_pythonpath"] == "."
    assert d["corrected_script_mode_import_exit"] == 0
    assert d["repository_root_import_context_required"] is True


def test_no_scientific_outcomes_were_exposed() -> None:
    d = _load()
    assert d["observations_loaded"] is False
    assert d["raw_prices_loaded"] is False
    assert d["forward_returns_materialized"] is False
    assert d["annual_effects_computed"] is False
    assert d["sign_flip_computed"] is False
    assert d["bh_computed"] is False
    assert d["direction_outcomes_inspected"] is False
    # M114 freezes the state at the failed M113 invocation.
    # A later authorized production result may legitimately exist.
    assert not HISTORICAL.exists()


def test_scientific_protocol_is_unchanged() -> None:
    d = _load()
    assert d["horizon_source_bars"] == 10
    assert d["alternative_horizon_tried"] is False
    assert d["scientific_protocol_modified"] is False
    assert d["runtime_implementation_modified"] is False


def test_new_invocation_authority_is_required() -> None:
    d = _load()
    assert d["corrected_invocation_authority_required"] is True
    assert d["runtime_invocation_authorized"] is False


def test_terminal_disposition() -> None:
    d = _load()
    assert (
        d["terminal_disposition"]
        == "DIRECTION_DISCOVERY_ONE_SHOT_CONSUMED_IMPORT_ENVIRONMENT_DEFECT_OUTCOMES_UNINSPECTED_CORRECTED_INVOCATION_AUTHORITY_REQUIRED"
    )
