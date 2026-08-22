from __future__ import annotations

import pytest

from src.research.reporting.confirmation_release_package import (
    ConfirmationReleasePackage,
)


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
        package=ConfirmationReleasePackage(
            release_execution_bridge_identity="sha256:" + "a" * 64,
            release_identity="sha256:" + "4" * 64,
            release_attestation_identity="sha256:" + "b" * 64,
            publication_identity="sha256:" + "c" * 64,
            result_identity="sha256:" + "d" * 64,
        ),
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

def test_confirmation_release_execution_rejects_release_identity_mismatch() -> None:
    import pytest

    from src.research.reporting.confirmation_execution_release_bridge import (
        ConfirmationExecutionReleaseBridge,
    )

    from src.research.reporting.confirmation_release_execution_bridge import (
        ConfirmationReleaseExecutionBridge,
    )

    from src.research.reporting.confirmation_release_execution import (
        ConfirmationReleaseExecution,
    )

    from src.research.reporting.confirmation_release_authority import (
        ConfirmationReleaseAuthority,
    )

    from src.research.reporting.confirmation_release_promotion import (
        ConfirmationReleasePromotion,
    )

    source_bridge = ConfirmationExecutionReleaseBridge(
        execution_package_identity="sha256:" + "1" * 64,
        execution_identity="sha256:" + "2" * 64,
        result_identity="sha256:" + "3" * 64,
        publication_result=("artifact.json",),
        release_identity="sha256:" + "4" * 64,
    )

    release_bridge = ConfirmationReleaseExecutionBridge(
        bridge=source_bridge,
    )

    authority = ConfirmationReleaseAuthority(
        publication_chain_identity="sha256:" + "5" * 64,
        release_chain_identity="sha256:" + "6" * 64,
        publication_package_identity="sha256:" + "7" * 64,
    )

    promotion = ConfirmationReleasePromotion(
        package=ConfirmationReleasePackage(
            release_execution_bridge_identity="sha256:" + "a" * 64,
            release_identity="sha256:" + "8" * 64,
            release_attestation_identity="sha256:" + "b" * 64,
            publication_identity="sha256:" + "c" * 64,
            result_identity="sha256:" + "d" * 64,
        ),
        )

    execution = ConfirmationReleaseExecution(
        bridge=release_bridge,
        authority=authority,
        promotion=promotion,
    )

    with pytest.raises(ValueError):
        execution.execute()
