from __future__ import annotations

from pathlib import Path


def test_confirmation_publication_promotion_can_promote_package(
    tmp_path: Path,
) -> None:
    from src.research.reporting.confirmation_publication_promotion import (
        ConfirmationPublicationPromotion,
    )
    from src.research.reporting.confirmation_release_package import (
        ConfirmationReleasePackage,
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

        result = promotion.promote(
            package=ConfirmationReleasePackage(
                release_execution_bridge_identity="sha256:" + "1" * 64,
                release_identity="sha256:" + "2" * 64,
                release_attestation_identity="sha256:" + "3" * 64,
                publication_identity="sha256:" + "4" * 64,
                result_identity="sha256:" + "5" * 64,
            ),
        )

    assert result.output_dir == (
        tmp_path / "published"
    )
