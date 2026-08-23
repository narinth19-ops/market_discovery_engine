from __future__ import annotations

from dataclasses import dataclass

from src.research.reporting.immutable_research_publication import (
    ImmutableResearchPublisher,
)

from src.research.reporting.confirmation_release_package import (
    ConfirmationReleasePackage,
)

from src.research.reporting.confirmation_release_package_verifier import (
    verify_confirmation_release_package_identity,
)


@dataclass(frozen=True)
class ConfirmationPublicationPromotion:
    publisher: ImmutableResearchPublisher

    def __init__(
        self,
        *,
        publisher: ImmutableResearchPublisher,
    ) -> None:
        if not isinstance(
            publisher,
            ImmutableResearchPublisher,
        ):
            raise TypeError(
                "publisher must be ImmutableResearchPublisher"
            )

        object.__setattr__(
            self,
            "publisher",
            publisher,
        )

    def promote(
        self,
        *,
        package: ConfirmationReleasePackage,
    ):
        if not isinstance(
            package,
            ConfirmationReleasePackage,
        ):
            raise TypeError(
                "package must be ConfirmationReleasePackage"
            )

        verify_confirmation_release_package_identity(
            package_identity=package.package_identity,
            release_execution_bridge_identity=(
                package.release_execution_bridge_identity
            ),
            release_identity=package.release_identity,
            release_attestation_identity=(
                package.release_attestation_identity
            ),
            publication_identity=package.publication_identity,
            result_identity=package.result_identity,
        )

        return self.publisher.promote()
