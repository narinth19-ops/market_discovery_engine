from __future__ import annotations

import pytest


def test_release_promotion_preserves_canonical_package_identity() -> None:
    from src.research.reporting.confirmation_release_package import (
        ConfirmationReleasePackage,
    )
    from src.research.reporting.confirmation_release_promotion import (
        ConfirmationReleasePromotion,
    )

    package = ConfirmationReleasePackage(
        release_execution_bridge_identity="sha256:" + "1" * 64,
        release_identity="sha256:" + "2" * 64,
        release_attestation_identity="sha256:" + "3" * 64,
        publication_identity="sha256:" + "4" * 64,
        result_identity="sha256:" + "5" * 64,
    )

    promotion = ConfirmationReleasePromotion(
        package=package,
    )

    assert promotion.package is package


def test_release_promotion_rejects_reconstructed_package() -> None:
    from src.research.reporting.confirmation_release_package import (
        ConfirmationReleasePackage,
    )
    from src.research.reporting.confirmation_release_promotion import (
        ConfirmationReleasePromotion,
    )

    package = ConfirmationReleasePackage(
        release_execution_bridge_identity="sha256:" + "1" * 64,
        release_identity="sha256:" + "2" * 64,
        release_attestation_identity="sha256:" + "3" * 64,
        publication_identity="sha256:" + "4" * 64,
        result_identity="sha256:" + "5" * 64,
    )

    reconstructed = ConfirmationReleasePackage(
        release_execution_bridge_identity="sha256:" + "1" * 64,
        release_identity="sha256:" + "2" * 64,
        release_attestation_identity="sha256:" + "3" * 64,
        publication_identity="sha256:" + "4" * 64,
        result_identity="sha256:" + "5" * 64,
    )

    promotion = ConfirmationReleasePromotion(
        package=reconstructed,
    )

    with pytest.raises(ValueError):
        promotion.promote(package=package)


def test_release_promotion_rejects_mutated_package_identity() -> None:
    from src.research.reporting.confirmation_release_package import (
        ConfirmationReleasePackage,
    )
    from src.research.reporting.confirmation_release_promotion import (
        ConfirmationReleasePromotion,
    )

    package = ConfirmationReleasePackage(
        release_execution_bridge_identity="sha256:" + "1" * 64,
        release_identity="sha256:" + "2" * 64,
        release_attestation_identity="sha256:" + "3" * 64,
        publication_identity="sha256:" + "4" * 64,
        result_identity="sha256:" + "5" * 64,
    )

    promotion = ConfirmationReleasePromotion(
        package=package,
    )

    with pytest.raises(ValueError):
        promotion.promote(
            package=package,
            package_identity="sha256:" + "9" * 64,
        )
