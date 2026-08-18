from __future__ import annotations

from pathlib import Path

import pytest


def test_confirmation_publication_execution_materialization_bridge_exists() -> None:
    from src.research.reporting.confirmation_publication_execution_materialization_bridge import (
        ConfirmationPublicationExecutionMaterializationBridge,
    )

    assert ConfirmationPublicationExecutionMaterializationBridge is not None


def test_confirmation_publication_execution_materialization_bridge_requires_boundary() -> None:
    from src.research.reporting.confirmation_publication_execution_materialization_bridge import (
        ConfirmationPublicationExecutionMaterializationBridge,
    )

    with pytest.raises(TypeError):
        ConfirmationPublicationExecutionMaterializationBridge(
            materialization_boundary=None,
        )


def test_confirmation_publication_execution_materialization_bridge_accepts_boundary() -> None:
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
        }
    )

    boundary = ConfirmationPublicationMaterializationBoundary(
        materializer=materializer,
    )

    bridge = ConfirmationPublicationExecutionMaterializationBridge(
        materialization_boundary=boundary,
    )

    assert (
        bridge.materialization_boundary
        == boundary
    )
