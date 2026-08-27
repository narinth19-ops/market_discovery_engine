import importlib
import inspect
import json
from pathlib import Path

import pytest


RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)


def _module():
    return importlib.import_module(
        "src.research.strategy."
        "generation3_m152_final_one_shot_execution"
    )


def _payload():
    from src.research.strategy.generation3_historical_evaluation_result_materializer import (
        compute_generation3_historical_evaluation_result_identity,
    )

    document = {
        "schema_version": 1,
        "strategy_scope": "DIRECTION_QUALIFIED_GENERATION3_FAMILY",
        "qualified_direction": "SHORT",
        "qualified_hypothesis_count": 5,
        "cost_scenarios": [
            "S00_EXPLICIT_ZERO",
            "S01_SPREAD",
            "S02_COMMISSION",
            "S03_SLIPPAGE",
            "S04_FINANCING",
            "S05_JOINT",
        ],
        "execution_contract_identity": "sha256:" + "1" * 64,
        "runtime_implementation_identity": "sha256:" + "2" * 64,
        "runtime_input_preflight_identity": "sha256:" + "3" * 64,
        "hypothesis_results": [],
    }
    document["historical_evaluation_result_identity"] = (
        compute_generation3_historical_evaluation_result_identity(document)
    )
    return document


def test_m152_final_boundary_has_no_override_arguments() -> None:
    m = _module()
    fn = m.execute_generation3_m152_final_one_shot_historical_evaluation
    assert tuple(inspect.signature(fn).parameters) == ()


def test_m152_success_validates_then_exclusive_publishes(
    monkeypatch, tmp_path
) -> None:
    m = _module()
    destination = tmp_path / "historical_evaluation_result.json"
    payload = _payload()
    calls = []

    monkeypatch.setattr(m, "GENERATION3_M152_RESULT_DESTINATION", destination)

    monkeypatch.setattr(
        m,
        "verify_generation3_authorized_launcher_authority",
        lambda: calls.append("authority"),
    )
    monkeypatch.setattr(
        m,
        "build_generation3_m150_production_historical_result_payload",
        lambda: calls.append("evaluate") or payload,
    )

    real_validate = m.validate_generation3_historical_evaluation_result

    def validate(document):
        calls.append("validate")
        real_validate(document)

    monkeypatch.setattr(
        m,
        "validate_generation3_historical_evaluation_result",
        validate,
    )

    m.execute_generation3_m152_final_one_shot_historical_evaluation()

    assert calls == ["authority", "evaluate", "validate"]
    assert json.loads(destination.read_text()) == payload


def test_m152_refuses_existing_result_before_evaluation(
    monkeypatch, tmp_path
) -> None:
    m = _module()
    destination = tmp_path / "historical_evaluation_result.json"
    destination.write_text("already exists")

    monkeypatch.setattr(m, "GENERATION3_M152_RESULT_DESTINATION", destination)

    called = False

    def forbidden():
        nonlocal called
        called = True
        raise AssertionError("evaluation must not occur")

    monkeypatch.setattr(
        m,
        "build_generation3_m150_production_historical_result_payload",
        forbidden,
    )

    with pytest.raises(RuntimeError, match="already exists"):
        m.execute_generation3_m152_final_one_shot_historical_evaluation()

    assert called is False


def test_m152_validation_failure_publishes_nothing(
    monkeypatch, tmp_path
) -> None:
    m = _module()
    destination = tmp_path / "historical_evaluation_result.json"

    monkeypatch.setattr(m, "GENERATION3_M152_RESULT_DESTINATION", destination)
    monkeypatch.setattr(
        m,
        "verify_generation3_authorized_launcher_authority",
        lambda: None,
    )
    monkeypatch.setattr(
        m,
        "build_generation3_m150_production_historical_result_payload",
        _payload,
    )
    monkeypatch.setattr(
        m,
        "validate_generation3_historical_evaluation_result",
        lambda _document: (_ for _ in ()).throw(ValueError("invalid")),
    )

    with pytest.raises(ValueError, match="invalid"):
        m.execute_generation3_m152_final_one_shot_historical_evaluation()

    assert not destination.exists()


def test_m152_import_does_not_execute_or_publish() -> None:
    assert not RESULT.exists()
    _module()
    assert not RESULT.exists()
