import importlib
import inspect
from pathlib import Path

import pytest


MODULE = (
    "src.research.strategy."
    "generation3_spread_acquisition_controlled_retry_execution_v1"
)

M154 = Path(
    "docs/strategy-research/generation-3/"
    "154-generation-3-spread-acquisition-controlled-retry-authority-v1.json"
)

M152_MANIFEST = Path(
    "data/external/generation3/empirical_spread/"
    "multiperiod_v1/acquisition_manifest.jsonl"
)

M152_RESULT = Path(
    "results/strategy_research/generation_3/"
    "152-generation-3-multiperiod-empirical-spread-acquisition-execution-v1.json"
)

M153 = Path(
    "results/strategy_research/generation_3/"
    "153-generation-3-spread-acquisition-missingness-forensics-v1.json"
)

RETRY_MANIFEST = Path(
    "data/external/generation3/empirical_spread/"
    "multiperiod_retry_v1/acquisition_manifest.jsonl"
)

RETRY_RESULT = Path(
    "results/strategy_research/generation_3/"
    "155-generation-3-spread-acquisition-controlled-retry-execution-v1.json"
)


def _module():
    return importlib.import_module(MODULE)


def test_execution_surface_is_explicit_and_no_override_surface() -> None:
    m = _module()

    function = (
        m.execute_generation3_spread_acquisition_controlled_retry_v1
    )

    signature = inspect.signature(function)

    assert list(signature.parameters) == []

    source = inspect.getsource(function)

    assert "EXACT_RETRY_UNIVERSE_ONLY" in source
    assert "retry_cell_ids" in source


def test_retry_uses_separate_destinations() -> None:
    m = _module()

    assert m.GENERATION3_RETRY_MANIFEST_PATH == RETRY_MANIFEST
    assert m.GENERATION3_RETRY_RESULT_PATH == RETRY_RESULT

    assert m.GENERATION3_RETRY_MANIFEST_PATH != M152_MANIFEST
    assert m.GENERATION3_RETRY_RESULT_PATH != M152_RESULT


def test_execution_preserves_predecessor_artifacts() -> None:
    m = _module()

    assert m.GENERATION3_M154_AUTHORITY_PATH == M154
    assert m.GENERATION3_M152_MANIFEST_PATH == M152_MANIFEST
    assert m.GENERATION3_M152_RESULT_PATH == M152_RESULT
    assert m.GENERATION3_M153_FORENSICS_PATH == M153


def test_existing_retry_destination_blocks_before_network(
    monkeypatch,
    tmp_path,
) -> None:
    m = _module()

    destination = tmp_path / "existing.jsonl"
    destination.write_text("{}\n")

    monkeypatch.setattr(
        m,
        "GENERATION3_RETRY_MANIFEST_PATH",
        destination,
    )

    network_called = False

    def forbidden(*args, **kwargs):
        nonlocal network_called
        network_called = True
        raise AssertionError("network must not be called")

    monkeypatch.setattr(m, "_execute_retry_network", forbidden)

    with pytest.raises(RuntimeError, match="already exists"):
        m.execute_generation3_spread_acquisition_controlled_retry_v1()

    assert network_called is False


def test_retry_scope_is_exactly_authorized_cells_only(
    monkeypatch,
    tmp_path,
) -> None:
    m = _module()

    retry_manifest = tmp_path / "retry.jsonl"
    retry_result = tmp_path / "retry-result.json"

    monkeypatch.setattr(
        m,
        "GENERATION3_RETRY_MANIFEST_PATH",
        retry_manifest,
    )
    monkeypatch.setattr(
        m,
        "GENERATION3_RETRY_RESULT_PATH",
        retry_result,
    )

    observed = {}

    def fake_network(*, retry_cell_ids):
        observed["retry_cell_ids"] = tuple(retry_cell_ids)
        return []

    monkeypatch.setattr(
        m,
        "_execute_retry_network",
        fake_network,
    )

    monkeypatch.setattr(
        m,
        "_publish_retry_artifacts",
        lambda **kwargs: None,
    )

    m.execute_generation3_spread_acquisition_controlled_retry_v1()

    assert len(observed["retry_cell_ids"]) == 8907
    assert len(set(observed["retry_cell_ids"])) == 8907


def test_execution_does_not_authorize_inference() -> None:
    m = _module()

    assert m.GENERATION3_REPRESENTATIVENESS_ASSESSMENT_AUTHORIZED is False
    assert m.GENERATION3_SPREAD_DISTRIBUTION_COMPUTATION_AUTHORIZED is False
    assert m.GENERATION3_ECONOMIC_EVALUATION_AUTHORIZED is False


def test_module_import_has_no_network_or_output_side_effects() -> None:
    assert not RETRY_MANIFEST.exists()
    assert not RETRY_RESULT.exists()

    _module()

    assert not RETRY_MANIFEST.exists()
    assert not RETRY_RESULT.exists()


def test_publication_failure_leaves_no_partial_artifacts(
    monkeypatch,
    tmp_path,
) -> None:
    m = _module()

    manifest = tmp_path / "retry.jsonl"
    result = tmp_path / "retry-result.json"

    monkeypatch.setattr(
        m,
        "GENERATION3_RETRY_MANIFEST_PATH",
        manifest,
    )
    monkeypatch.setattr(
        m,
        "GENERATION3_RETRY_RESULT_PATH",
        result,
    )

    real_write_text = Path.write_text

    def fail_result_write(self, *args, **kwargs):
        if self == result:
            raise OSError("simulated result publication failure")
        return real_write_text(self, *args, **kwargs)

    monkeypatch.setattr(
        Path,
        "write_text",
        fail_result_write,
    )

    with pytest.raises(
        OSError,
        match="simulated result publication failure",
    ):
        m._publish_retry_artifacts(
            retry_cell_ids=("A",),
            retry_rows=[
                {
                    "cell_id": "A",
                    "status": "REJECTED",
                }
            ],
        )

    assert not manifest.exists()
    assert not result.exists()


def test_publication_refuses_existing_result_before_manifest_creation(
    monkeypatch,
    tmp_path,
) -> None:
    m = _module()

    manifest = tmp_path / "retry.jsonl"
    result = tmp_path / "retry-result.json"

    result.write_text("{}\n")

    monkeypatch.setattr(
        m,
        "GENERATION3_RETRY_MANIFEST_PATH",
        manifest,
    )
    monkeypatch.setattr(
        m,
        "GENERATION3_RETRY_RESULT_PATH",
        result,
    )

    with pytest.raises(
        RuntimeError,
        match="already exists",
    ):
        m._publish_retry_artifacts(
            retry_cell_ids=("A",),
            retry_rows=[],
        )

    assert not manifest.exists()
    assert result.read_text() == "{}\n"


def test_publication_refuses_existing_manifest_before_result_creation(
    monkeypatch,
    tmp_path,
) -> None:
    m = _module()

    manifest = tmp_path / "retry.jsonl"
    result = tmp_path / "retry-result.json"

    manifest.write_text("{}\n")

    monkeypatch.setattr(
        m,
        "GENERATION3_RETRY_MANIFEST_PATH",
        manifest,
    )
    monkeypatch.setattr(
        m,
        "GENERATION3_RETRY_RESULT_PATH",
        result,
    )

    with pytest.raises(
        RuntimeError,
        match="already exists",
    ):
        m._publish_retry_artifacts(
            retry_cell_ids=("A",),
            retry_rows=[],
        )

    assert manifest.read_text() == "{}\n"
    assert not result.exists()
