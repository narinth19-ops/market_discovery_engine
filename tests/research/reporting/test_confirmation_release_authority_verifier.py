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


def test_confirmation_release_authority_verifier_exists() -> None:
    from src.research.reporting.confirmation_release_authority_verifier import (
        verify_confirmation_release_authority_identity,
    )

    assert callable(
        verify_confirmation_release_authority_identity
    )


def test_confirmation_release_authority_verifier_accepts_valid_identity() -> None:
    from src.research.reporting.confirmation_release_authority_verifier import (
        verify_confirmation_release_authority_identity,
    )

    authority = _authority()

    result = verify_confirmation_release_authority_identity(
        authority_identity=authority.authority_identity,
        publication_chain_identity=(
            authority.publication_chain_identity
        ),
        release_chain_identity=(
            authority.release_chain_identity
        ),
        publication_package_identity=(
            authority.publication_package_identity
        ),
    )

    assert result == authority.authority_identity


def test_confirmation_release_authority_verifier_rejects_mutation() -> None:
    from src.research.reporting.confirmation_release_authority_verifier import (
        verify_confirmation_release_authority_identity,
    )

    authority = _authority()

    with pytest.raises(
        ValueError,
        match="confirmation release authority identity mismatch",
    ):
        verify_confirmation_release_authority_identity(
            authority_identity=authority.authority_identity,
            publication_chain_identity=(
                "sha256:" + "9" * 64
            ),
            release_chain_identity=(
                authority.release_chain_identity
            ),
            publication_package_identity=(
                authority.publication_package_identity
            ),
        )
