from __future__ import annotations

from pathlib import Path

import pytest


def test_confirmation_publication_materialization_boundary_exists() -> None:
    from src.research.reporting.confirmation_publication_materialization_boundary import (
        ConfirmationPublicationMaterializationBoundary,
    )

    assert ConfirmationPublicationMaterializationBoundary is not None


def test_confirmation_publication_materialization_boundary_requires_materializer() -> None:
    from src.research.reporting.confirmation_publication_materialization_boundary import (
        ConfirmationPublicationMaterializationBoundary,
    )

    with pytest.raises(TypeError):
        ConfirmationPublicationMaterializationBoundary(
            materializer=None,
        )


def test_confirmation_publication_materialization_boundary_accepts_materializer() -> None:
    from src.research.reporting.confirmation_publication_artifact_materializer import (
        ConfirmationPublicationArtifactMaterializer,
    )
    from src.research.reporting.confirmation_publication_materialization_boundary import (
        ConfirmationPublicationMaterializationBoundary,
    )

    materializer = ConfirmationPublicationArtifactMaterializer(
        artifacts={
            "result.json": b"{}",
        }
    )

    boundary = ConfirmationPublicationMaterializationBoundary(
        materializer=materializer,
    )

    assert boundary.materializer == materializer
