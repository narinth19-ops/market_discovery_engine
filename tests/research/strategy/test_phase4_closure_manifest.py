from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase4_closure_manifest_exists() -> None:
    from src.research.strategy.phase4_closure_manifest import (
        Phase4ClosureManifest,
    )

    assert is_dataclass(
        Phase4ClosureManifest
    )


def test_phase4_closure_manifest_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase4_closure_manifest import (
        Phase4ClosureManifest,
    )

    assert (
        Phase4ClosureManifest
        .__dataclass_params__
        .frozen
    )

    names = {
        field.name
        for field in fields(
            Phase4ClosureManifest
        )
    }

    assert names == {
        "publication_verification_identity",
        "phase4_closure_manifest_identity",
    }


def test_phase4_closure_manifest_requires_sha256_identities() -> None:
    from src.research.strategy.phase4_closure_manifest import (
        Phase4ClosureManifest,
    )

    try:
        Phase4ClosureManifest(
            publication_verification_identity="",
            phase4_closure_manifest_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase4_closure_manifest_preserves_verification_lineage() -> None:
    from src.research.strategy.phase4_closure_manifest import (
        Phase4ClosureManifest,
    )

    obj = Phase4ClosureManifest(
        publication_verification_identity=(
            "sha256:" + "a" * 64
        ),
        phase4_closure_manifest_identity=(
            "sha256:" + "b" * 64
        ),
    )

    assert obj.publication_verification_identity.startswith(
        "sha256:"
    )
    assert obj.phase4_closure_manifest_identity.startswith(
        "sha256:"
    )
