from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase3b_release_chain_exists() -> None:
    from src.research.strategy.phase3b_release_chain import (
        Phase3BReleaseChain,
    )

    assert is_dataclass(
        Phase3BReleaseChain
    )


def test_phase3b_release_chain_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase3b_release_chain import (
        Phase3BReleaseChain,
    )

    assert (
        Phase3BReleaseChain
        .__dataclass_params__
        .frozen
    )

    names = {
        field.name
        for field in fields(
            Phase3BReleaseChain
        )
    }

    assert names == {
        "release_package_identity",
        "release_chain_identity",
    }


def test_phase3b_release_chain_requires_sha256_identities() -> None:
    from src.research.strategy.phase3b_release_chain import (
        Phase3BReleaseChain,
    )

    try:
        Phase3BReleaseChain(
            release_package_identity="",
            release_chain_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase3b_release_chain_preserves_release_package_boundary() -> None:
    from src.research.strategy.phase3b_release_chain import (
        Phase3BReleaseChain,
    )

    obj = Phase3BReleaseChain(
        release_package_identity=(
            "sha256:"
            + "a" * 64
        ),
        release_chain_identity=(
            "sha256:"
            + "b" * 64
        ),
    )

    assert obj.release_package_identity.startswith(
        "sha256:"
    )

    assert obj.release_chain_identity.startswith(
        "sha256:"
    )
