from __future__ import annotations

import pytest


def _authority():
    from src.research.reporting.confirmation_release_authority import (
        ConfirmationReleaseAuthority,
    )

    return ConfirmationReleaseAuthority(
        publication_chain_identity="sha256:" + "1" * 64,
        release_chain_identity="sha256:" + "2" * 64,
        publication_package_identity="sha256:" + "3" * 64,
    )


def _promotion():
    from src.research.reporting.confirmation_release_promotion import (
        ConfirmationReleasePromotion,
    )

    return ConfirmationReleasePromotion(
        release_chain_identity="sha256:" + "4" * 64,
    )


def test_confirmation_release_execution_exists() -> None:
    from src.research.reporting.confirmation_release_execution import (
        ConfirmationReleaseExecution,
    )

    assert ConfirmationReleaseExecution is not None


def test_confirmation_release_execution_requires_authority() -> None:
    from src.research.reporting.confirmation_release_execution import (
        ConfirmationReleaseExecution,
    )

    with pytest.raises(TypeError):
        ConfirmationReleaseExecution(
            authority="invalid",
        )


def test_confirmation_release_execution_accepts_valid_authority() -> None:
    from src.research.reporting.confirmation_release_execution import (
        ConfirmationReleaseExecution,
    )

    execution = ConfirmationReleaseExecution(
        authority=_authority(),
        promotion=_promotion(),
    )

    assert execution.authority.authority_identity.startswith(
        "sha256:"
    )
