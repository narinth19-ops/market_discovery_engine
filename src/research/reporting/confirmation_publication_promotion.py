from __future__ import annotations

from dataclasses import dataclass

from src.research.reporting.immutable_research_publication import (
    ImmutableResearchPublisher,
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


    def promote(self):
        return self.publisher.promote()
