from __future__ import annotations

import pytest


def _execution():
    from src.research.reporting.confirmation_release_authority import (
        ConfirmationReleaseAuthority,
    )
    from src.research.reporting.confirmation_release_execution import (
        ConfirmationReleaseExecution,
    )

    authority = ConfirmationReleaseAuthority(
        publication_chain_identity="sha256:" + "1" * 64,
        release_chain_identity="sha256:" + "2" * 64,
        publication_package_identity="sha256:" + "3" * 64,
    )

    return ConfirmationReleaseExecution(
        authority=authority,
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
        execution=_execution(),
    )

    assert (
        promotion.execution.authority.authority_identity.startswith(
            "sha256:"
        )
    )
