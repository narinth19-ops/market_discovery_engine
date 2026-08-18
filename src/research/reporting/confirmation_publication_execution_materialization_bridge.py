from __future__ import annotations

from dataclasses import dataclass

from src.research.reporting.confirmation_publication_materialization_boundary import (
    ConfirmationPublicationMaterializationBoundary,
)


@dataclass(frozen=True)
class ConfirmationPublicationExecutionMaterializationBridge:
    materialization_boundary: ConfirmationPublicationMaterializationBoundary

    def __init__(
        self,
        *,
        materialization_boundary: ConfirmationPublicationMaterializationBoundary,
    ) -> None:
        if not isinstance(
            materialization_boundary,
            ConfirmationPublicationMaterializationBoundary,
        ):
            raise TypeError(
                "materialization_boundary must be "
                "ConfirmationPublicationMaterializationBoundary"
            )

        object.__setattr__(
            self,
            "materialization_boundary",
            materialization_boundary,
        )


    def execute(
        self,
        staging_dir,
    ) -> tuple[str, ...]:
        return (
            self.materialization_boundary
            .materializer
            .materialize(staging_dir)
        )
