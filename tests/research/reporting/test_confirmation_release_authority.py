from __future__ import annotations


def test_confirmation_release_authority_exists() -> None:
    from src.research.reporting.confirmation_release_authority import (
        ConfirmationReleaseAuthority,
    )

    assert ConfirmationReleaseAuthority is not None


def test_confirmation_release_authority_identity_is_deterministic() -> None:
    from src.research.reporting.confirmation_release_authority import (
        ConfirmationReleaseAuthority,
    )

    first = ConfirmationReleaseAuthority(
        publication_chain_identity="sha256:" + "1" * 64,
        release_chain_identity="sha256:" + "2" * 64,
        publication_package_identity="sha256:" + "3" * 64,
    )

    second = ConfirmationReleaseAuthority(
        publication_chain_identity="sha256:" + "1" * 64,
        release_chain_identity="sha256:" + "2" * 64,
        publication_package_identity="sha256:" + "3" * 64,
    )

    assert (
        first.authority_identity
        ==
        second.authority_identity
    )


def test_confirmation_release_authority_binds_release_inputs() -> None:
    from src.research.reporting.confirmation_release_authority import (
        ConfirmationReleaseAuthority,
    )

    authority = ConfirmationReleaseAuthority(
        publication_chain_identity="sha256:" + "1" * 64,
        release_chain_identity="sha256:" + "2" * 64,
        publication_package_identity="sha256:" + "3" * 64,
    )

    assert (
        authority.release_chain_identity
        ==
        "sha256:" + "2" * 64
    )
