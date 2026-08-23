from __future__ import annotations

import pytest


def test_confirmation_publication_promotion_rejects_invalid_release_package_identity(
    tmp_path,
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

    package = ConfirmationReleasePackage(
        release_execution_bridge_identity="sha256:" + "1" * 64,
        release_identity="sha256:" + "2" * 64,
        release_attestation_identity="sha256:" + "3" * 64,
        publication_identity="sha256:" + "4" * 64,
        result_identity="sha256:" + "5" * 64,
    )

    object.__setattr__(
        package,
        "package_identity",
        "sha256:" + "0" * 64,
    )

    with publisher as staging:
        (staging / "result.json").write_bytes(
            b"{}",
        )

        publisher.verify(
            ("result.json",),
        )

        with pytest.raises(ValueError):
            promotion.promote(
                package=package,
            )
