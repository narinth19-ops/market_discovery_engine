from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase3_robustness_artifact_materializer_exists_as_frozen_boundary() -> None:
    from src.research.strategy.phase3_robustness_artifact_materializer import (
        Phase3RobustnessArtifactMaterializer,
    )

    assert is_dataclass(Phase3RobustnessArtifactMaterializer)
    assert (
        Phase3RobustnessArtifactMaterializer
        .__dataclass_params__
        .frozen
        is True
    )


def test_phase3_robustness_artifact_materializer_has_only_artifact_state() -> None:
    from src.research.strategy.phase3_robustness_artifact_materializer import (
        Phase3RobustnessArtifactMaterializer,
    )

    names = {
        field.name
        for field in fields(Phase3RobustnessArtifactMaterializer)
    }

    forbidden = {
        "trades",
        "evaluator",
        "output_path",
        "result",
        "staging_dir",
    }

    assert names.isdisjoint(forbidden)


def test_phase3_robustness_artifact_materializer_exposes_materialize() -> None:
    from src.research.strategy.phase3_robustness_artifact_materializer import (
        Phase3RobustnessArtifactMaterializer,
    )

    assert hasattr(
        Phase3RobustnessArtifactMaterializer,
        "materialize",
    )


def test_phase3_robustness_artifact_materializer_rejects_unsafe_paths() -> None:
    import pytest

    from src.research.strategy.phase3_robustness_artifact_materializer import (
        Phase3RobustnessArtifactMaterializer,
    )

    with pytest.raises(ValueError):
        Phase3RobustnessArtifactMaterializer(
            artifacts={
                "../escape.txt": b"x",
            }
        )


def test_phase3_robustness_artifact_materializer_rejects_non_bytes_payload() -> None:
    import pytest

    from src.research.strategy.phase3_robustness_artifact_materializer import (
        Phase3RobustnessArtifactMaterializer,
    )

    with pytest.raises(TypeError):
        Phase3RobustnessArtifactMaterializer(
            artifacts={
                "result.json": "invalid",  # type: ignore[arg-type]
            }
        )


def test_phase3_robustness_artifact_materializer_writes_declared_artifacts_only(
    tmp_path,
) -> None:
    from src.research.strategy.phase3_robustness_artifact_materializer import (
        Phase3RobustnessArtifactMaterializer,
    )

    materializer = Phase3RobustnessArtifactMaterializer(
        artifacts={
            "result.json": b'{"status":"ok"}',
            "summary.txt": b"summary",
        }
    )

    written = materializer.materialize(tmp_path)

    assert written == (
        "result.json",
        "summary.txt",
    )

    assert (tmp_path / "result.json").read_bytes() == b'{"status":"ok"}'
    assert (tmp_path / "summary.txt").read_bytes() == b"summary"
