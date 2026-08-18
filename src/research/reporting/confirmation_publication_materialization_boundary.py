from __future__ import annotations

from dataclasses import dataclass

from src.research.reporting.confirmation_publication_artifact_materializer import (
    ConfirmationPublicationArtifactMaterializer,
)


@dataclass(frozen=True)
class ConfirmationPublicationMaterializationBoundary:
    materializer: ConfirmationPublicationArtifactMaterializer

    def __init__(
        self,
        *,
        materializer: ConfirmationPublicationArtifactMaterializer,
    ) -> None:
        if not isinstance(
            materializer,
            ConfirmationPublicationArtifactMaterializer,
        ):
            raise TypeError(
                "materializer must be "
                "ConfirmationPublicationArtifactMaterializer"
            )

        object.__setattr__(
            self,
            "materializer",
            materializer,
        )
