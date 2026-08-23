from __future__ import annotations

from pathlib import Path


def test_confirmation_publication_execution_materialization_bridge_executes_materialization(
    tmp_path: Path,
) -> None:
    from src.research.reporting.confirmation_publication_artifact_materializer import (
        ConfirmationPublicationArtifactMaterializer,
    )
    from src.research.reporting.confirmation_publication_materialization_boundary import (
        ConfirmationPublicationMaterializationBoundary,
    )
    from src.research.reporting.confirmation_publication_execution_materialization_bridge import (
        ConfirmationPublicationExecutionMaterializationBridge,
    )

    materializer = ConfirmationPublicationArtifactMaterializer(
        artifacts={
            "result.json": b"{}",
        },
    )

    boundary = ConfirmationPublicationMaterializationBoundary(
        materializer=materializer,
    )

    bridge = ConfirmationPublicationExecutionMaterializationBridge(
        materialization_boundary=boundary,
    )

    result = bridge.execute(
        tmp_path,
    )

    assert result == (
        "result.json",
    )

    assert (
        tmp_path / "result.json"
    ).read_bytes() == b"{}"
