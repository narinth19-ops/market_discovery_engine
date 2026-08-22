from __future__ import annotations

import pytest

from src.research.reporting.confirmation_release_authority import (
    ConfirmationReleaseAuthority,
)
from src.research.reporting.confirmation_release_execution import (
    ConfirmationReleaseExecution,
)
from src.research.reporting.confirmation_release_package import (
    ConfirmationReleasePackage,
)
from src.research.reporting.confirmation_release_promotion import (
    ConfirmationReleasePromotion,
)


def _package() -> ConfirmationReleasePackage:
    return ConfirmationReleasePackage(
        release_execution_bridge_identity="sha256:" + "1" * 64,
        release_identity="sha256:" + "2" * 64,
        release_attestation_identity="sha256:" + "3" * 64,
        publication_identity="sha256:" + "4" * 64,
        result_identity="sha256:" + "5" * 64,
    )


def _authority() -> ConfirmationReleaseAuthority:
    return ConfirmationReleaseAuthority(
        publication_chain_identity="sha256:" + "6" * 64,
        release_chain_identity="sha256:" + "2" * 64,
        publication_package_identity="sha256:" + "7" * 64,
    )


def test_release_promotion_returns_exact_package_carrier() -> None:
    package = _package()
    promotion = ConfirmationReleasePromotion(
        package=package,
    )

    returned = promotion.promote()

    assert returned is package


def test_release_execution_returns_exact_package_carrier() -> None:
    package = _package()
    promotion = ConfirmationReleasePromotion(
        package=package,
    )
    execution = ConfirmationReleaseExecution(
        authority=_authority(),
        promotion=promotion,
    )

    result = execution.execute()

    assert result is package


def test_release_result_preserves_all_package_lineage_fields() -> None:
    package = _package()
    returned = ConfirmationReleasePromotion(
        package=package,
    ).promote()

    for field_name in (
        "package_identity",
        "release_execution_bridge_identity",
        "release_identity",
        "release_attestation_identity",
        "publication_identity",
        "result_identity",
    ):
        assert getattr(returned, field_name) == getattr(
            package,
            field_name,
        )


def test_release_promotion_rejects_mutated_identity_before_returning_carrier() -> None:
    package = _package()
    promotion = ConfirmationReleasePromotion(
        package=package,
    )

    with pytest.raises(ValueError, match="package identity"):
        promotion.promote(
            package_identity="sha256:" + "9" * 64,
        )
