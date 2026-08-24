from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase3b_release_boundary_exists() -> None:
    from src.research.strategy.phase3b_release_boundary import (
        Phase3BReleaseBoundary,
    )

    assert is_dataclass(Phase3BReleaseBoundary)


def test_phase3b_release_boundary_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase3b_release_boundary import (
        Phase3BReleaseBoundary,
    )

    assert Phase3BReleaseBoundary.__dataclass_params__.frozen

    names = {
        field.name
        for field in fields(Phase3BReleaseBoundary)
    }

    assert names == {
        "evidence_package_identity",
        "release_identity",
    }


def test_phase3b_release_boundary_requires_sha256_identities() -> None:
    from src.research.strategy.phase3b_release_boundary import (
        Phase3BReleaseBoundary,
    )

    try:
        Phase3BReleaseBoundary(
            evidence_package_identity="",
            release_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase3b_release_boundary_preserves_package_lineage_boundary() -> None:
    from src.research.strategy.phase3b_release_boundary import (
        Phase3BReleaseBoundary,
    )

    obj = Phase3BReleaseBoundary(
        evidence_package_identity="sha256:" + "a" * 64,
        release_identity="sha256:" + "b" * 64,
    )

    assert obj.evidence_package_identity.startswith(
        "sha256:"
    )
