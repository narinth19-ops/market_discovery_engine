from __future__ import annotations

import pytest


def test_confirmation_publication_artifact_materializer_exists() -> None:
    from src.research.reporting.confirmation_publication_artifact_materializer import (
        ConfirmationPublicationArtifactMaterializer,
    )

    assert ConfirmationPublicationArtifactMaterializer is not None


def test_confirmation_publication_artifact_materializer_rejects_empty_payload() -> None:
    from src.research.reporting.confirmation_publication_artifact_materializer import (
        ConfirmationPublicationArtifactMaterializer,
    )

    with pytest.raises(ValueError):
        ConfirmationPublicationArtifactMaterializer(
            artifacts={}
        )


def test_confirmation_publication_artifact_materializer_accepts_payload() -> None:
    from src.research.reporting.confirmation_publication_artifact_materializer import (
        ConfirmationPublicationArtifactMaterializer,
    )

    materializer = ConfirmationPublicationArtifactMaterializer(
        artifacts={
            "manifest.json": b"{}",
        }
    )

    assert materializer is not None
