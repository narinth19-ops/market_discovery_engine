from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase3b_release_package_exists() -> None:
    from src.research.strategy.phase3b_release_package import (
        Phase3BReleasePackage,
    )

    assert is_dataclass(Phase3BReleasePackage)


def test_phase3b_release_package_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase3b_release_package import (
        Phase3BReleasePackage,
    )

    assert Phase3BReleasePackage.__dataclass_params__.frozen

    names = {
        field.name
        for field in fields(Phase3BReleasePackage)
    }

    assert names == {
        "release_identity",
        "package_identity",
    }


def test_phase3b_release_package_requires_sha256_identities() -> None:
    from src.research.strategy.phase3b_release_package import (
        Phase3BReleasePackage,
    )

    try:
        Phase3BReleasePackage(
            release_identity="",
            package_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase3b_release_package_preserves_release_lineage_boundary() -> None:
    from src.research.strategy.phase3b_release_package import (
        Phase3BReleasePackage,
    )

    obj = Phase3BReleasePackage(
        release_identity="sha256:" + "a" * 64,
        package_identity="sha256:" + "b" * 64,
    )

    assert obj.release_identity.startswith(
        "sha256:"
    )
