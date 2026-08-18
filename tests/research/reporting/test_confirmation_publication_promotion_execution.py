from __future__ import annotations

from pathlib import Path


def test_confirmation_publication_promotion_can_promote_package(
    tmp_path: Path,
) -> None:
    from src.research.reporting.confirmation_publication_promotion import (
        ConfirmationPublicationPromotion,
    )
    from src.research.reporting.immutable_research_publication import (
        ImmutableResearchPublisher,
    )

    publisher = ImmutableResearchPublisher(
        tmp_path / "published",
    )

    promotion = ConfirmationPublicationPromotion(
        publisher=publisher,
    )

    with publisher as staging:
        (staging / "result.json").write_bytes(
            b"{}",
        )

        publisher.verify(
            ("result.json",),
        )

        result = promotion.promote()

    assert result.output_dir == (
        tmp_path / "published"
    )
