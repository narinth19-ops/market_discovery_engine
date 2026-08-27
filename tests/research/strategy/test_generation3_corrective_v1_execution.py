import importlib
import inspect
from pathlib import Path


ORIGINAL = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

CORRECTIVE = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result_corrective_v1.json"
)


def _module():
    return importlib.import_module(
        "src.research.strategy."
        "generation3_corrective_v1_execution"
    )


def test_corrective_v1_has_no_override_surface() -> None:
    m = _module()

    fn = m.execute_generation3_corrective_v1_historical_evaluation

    assert tuple(inspect.signature(fn).parameters) == ()


def test_corrective_v1_uses_separate_destination() -> None:
    m = _module()

    assert m.GENERATION3_CORRECTIVE_V1_RESULT_DESTINATION == CORRECTIVE
    assert m.GENERATION3_CORRECTIVE_V1_RESULT_DESTINATION != ORIGINAL


def test_corrective_v1_import_preserves_original_result() -> None:
    assert ORIGINAL.is_file()
    assert not CORRECTIVE.exists()

    _module()

    assert ORIGINAL.is_file()
    assert not CORRECTIVE.exists()


def test_corrective_v1_success_validates_and_exclusive_creates(
    monkeypatch,
    tmp_path,
) -> None:
    m = _module()

    destination = tmp_path / "corrective.json"
    original = tmp_path / "original.json"
    original.write_bytes(b"preserved-original")

    payload = {"payload": "corrected"}
    calls = []

    monkeypatch.setattr(
        m,
        "GENERATION3_CORRECTIVE_V1_RESULT_DESTINATION",
        destination,
    )
    monkeypatch.setattr(
        m,
        "GENERATION3_CORRECTIVE_V1_ORIGINAL_RESULT",
        original,
    )
    monkeypatch.setattr(
        m,
        "GENERATION3_CORRECTIVE_V1_ORIGINAL_RESULT_SHA256",
        m._sha256(original),
    )
    monkeypatch.setattr(
        m,
        "build_generation3_m150_production_historical_result_payload",
        lambda: calls.append("build") or payload,
    )
    monkeypatch.setattr(
        m,
        "validate_generation3_historical_evaluation_result",
        lambda document: calls.append(("validate", document)),
    )

    before = original.read_bytes()

    m.execute_generation3_corrective_v1_historical_evaluation()

    assert calls == [
        "build",
        ("validate", payload),
    ]
    assert original.read_bytes() == before
    assert destination.is_file()


def test_corrective_v1_existing_destination_fails_before_evaluation(
    monkeypatch,
    tmp_path,
) -> None:
    import pytest

    m = _module()

    destination = tmp_path / "corrective.json"
    destination.write_text("existing")

    original = tmp_path / "original.json"
    original.write_bytes(b"preserved-original")

    monkeypatch.setattr(
        m,
        "GENERATION3_CORRECTIVE_V1_RESULT_DESTINATION",
        destination,
    )
    monkeypatch.setattr(
        m,
        "GENERATION3_CORRECTIVE_V1_ORIGINAL_RESULT",
        original,
    )
    monkeypatch.setattr(
        m,
        "GENERATION3_CORRECTIVE_V1_ORIGINAL_RESULT_SHA256",
        m._sha256(original),
    )

    called = False

    def forbidden():
        nonlocal called
        called = True
        raise AssertionError("evaluation must not run")

    monkeypatch.setattr(
        m,
        "build_generation3_m150_production_historical_result_payload",
        forbidden,
    )

    with pytest.raises(RuntimeError, match="already exists"):
        m.execute_generation3_corrective_v1_historical_evaluation()

    assert called is False


def test_corrective_v1_validation_failure_publishes_nothing(
    monkeypatch,
    tmp_path,
) -> None:
    import pytest

    m = _module()

    destination = tmp_path / "corrective.json"
    original = tmp_path / "original.json"
    original.write_bytes(b"preserved-original")

    monkeypatch.setattr(
        m,
        "GENERATION3_CORRECTIVE_V1_RESULT_DESTINATION",
        destination,
    )
    monkeypatch.setattr(
        m,
        "GENERATION3_CORRECTIVE_V1_ORIGINAL_RESULT",
        original,
    )
    monkeypatch.setattr(
        m,
        "GENERATION3_CORRECTIVE_V1_ORIGINAL_RESULT_SHA256",
        m._sha256(original),
    )
    monkeypatch.setattr(
        m,
        "build_generation3_m150_production_historical_result_payload",
        lambda: {"invalid": True},
    )
    monkeypatch.setattr(
        m,
        "validate_generation3_historical_evaluation_result",
        lambda _document: (_ for _ in ()).throw(
            ValueError("invalid corrective payload")
        ),
    )

    with pytest.raises(ValueError, match="invalid corrective payload"):
        m.execute_generation3_corrective_v1_historical_evaluation()

    assert not destination.exists()
