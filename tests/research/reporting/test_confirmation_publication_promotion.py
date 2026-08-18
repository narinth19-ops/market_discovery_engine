from __future__ import annotations

from pathlib import Path

import pytest


def test_confirmation_publication_promotion_exists() -> None:
    from src.research.reporting.confirmation_publication_promotion import (
        ConfirmationPublicationPromotion,
    )

    assert ConfirmationPublicationPromotion is not None


def test_confirmation_publication_promotion_requires_publisher() -> None:
    from src.research.reporting.confirmation_publication_promotion import (
        ConfirmationPublicationPromotion,
    )

    with pytest.raises(TypeError):
        ConfirmationPublicationPromotion(
            publisher=None,
        )


def test_confirmation_publication_promotion_accepts_publisher() -> None:
    from src.research.reporting.confirmation_publication_promotion import (
        ConfirmationPublicationPromotion,
    )
    from src.research.reporting.immutable_research_publication import (
        ImmutableResearchPublisher,
    )

    publisher = ImmutableResearchPublisher(
        Path("/tmp/test-confirmation-publication")
    )

    promotion = ConfirmationPublicationPromotion(
        publisher=publisher,
    )

    assert promotion.publisher == publisher
