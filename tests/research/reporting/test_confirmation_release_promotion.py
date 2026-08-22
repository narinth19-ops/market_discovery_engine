from __future__ import annotations

import pytest

from src.research.reporting.confirmation_release_package import (
    ConfirmationReleasePackage,
)


def _execution():
    from src.research.reporting.confirmation_release_authority import (
        ConfirmationReleaseAuthority,
    )
    from src.research.reporting.confirmation_release_execution import (
        ConfirmationReleaseExecution,
    )
    from src.research.reporting.confirmation_release_promotion import (
        ConfirmationReleasePromotion,
    )

    authority = ConfirmationReleaseAuthority(
        publication_chain_identity="sha256:" + "1" * 64,
        release_chain_identity="sha256:" + "2" * 64,
        publication_package_identity="sha256:" + "3" * 64,
    )

    promotion = ConfirmationReleasePromotion(
        package=ConfirmationReleasePackage(
            release_execution_bridge_identity="sha256:" + "a" * 64,
            release_identity="sha256:" + "4" * 64,
            release_attestation_identity="sha256:" + "b" * 64,
            publication_identity="sha256:" + "c" * 64,
            result_identity="sha256:" + "d" * 64,
        ),
        )

    return ConfirmationReleaseExecution(
        authority=authority,
        promotion=promotion,
    )


def test_confirmation_release_promotion_exists() -> None:
    from src.research.reporting.confirmation_release_promotion import (
        ConfirmationReleasePromotion,
    )

    assert ConfirmationReleasePromotion is not None


def test_confirmation_release_promotion_requires_execution() -> None:
    from src.research.reporting.confirmation_release_promotion import (
        ConfirmationReleasePromotion,
    )

    with pytest.raises(TypeError):
        ConfirmationReleasePromotion(
            execution="invalid",
        )


def test_confirmation_release_promotion_accepts_execution() -> None:
    from src.research.reporting.confirmation_release_promotion import (
        ConfirmationReleasePromotion,
    )

    promotion = ConfirmationReleasePromotion(
        package=ConfirmationReleasePackage(
            release_execution_bridge_identity="sha256:" + "a" * 64,
            release_identity="sha256:" + "4" * 64,
            release_attestation_identity="sha256:" + "b" * 64,
            publication_identity="sha256:" + "c" * 64,
            result_identity="sha256:" + "d" * 64,
        ),
        )

    assert promotion.package.release_identity.startswith(
        "sha256:"
    )
