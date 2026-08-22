from __future__ import annotations

from dataclasses import dataclass

from src.research.reporting.immutable_research_publication import (
    ImmutableResearchPublisher,
)
from src.research.reporting.confirmation_release_package import (
    ConfirmationReleasePackage,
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

        return self.publisher.promote()
