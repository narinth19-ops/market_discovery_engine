from __future__ import annotations


def test_confirmation_release_promotion_exposes_promote() -> None:
    from src.research.reporting.confirmation_release_promotion import (
        ConfirmationReleasePromotion,
    )

    assert hasattr(
        ConfirmationReleasePromotion,
        "promote",
    )
