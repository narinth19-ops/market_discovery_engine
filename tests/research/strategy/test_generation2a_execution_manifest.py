from __future__ import annotations

from dataclasses import FrozenInstanceError

import pytest


SHA_A = "sha256:" + "a" * 64
SHA_B = "sha256:" + "b" * 64
SHA_C = "sha256:" + "c" * 64
SHA_D = "sha256:" + "d" * 64
SHA_E = "sha256:" + "e" * 64
SHA_F = "sha256:" + "f" * 64


def _module():
    from src.research.strategy import generation2a_execution_manifest

    return generation2a_execution_manifest


def ledger_identities(module):
    return tuple(
        (sid, SHA_A)
        for sid in module.GENERATION2A_STRATEGY_IDS
    )


def manifest(module, **overrides):
    values = dict(
        manifest_version=1,
        design_identity=SHA_B,
        repository_commit="2c0b1277bb0577e00811c7b4eaf9fea2031ff207",
        phase2b_batch_result_identity=SHA_C,
        ledger_identities=ledger_identities(module),
        ledger_ingress_code_identity=SHA_D,
        normalized_evaluator_code_identity=SHA_E,
        batch_evaluator_code_identity=SHA_F,
        primary_outcome="gross_barrier_return",
    )
    values.update(overrides)
    return module.Generation2AExecutionManifest(**values)


def test_generation2a_execution_manifest_exists() -> None:
    module = _module()

    assert hasattr(module, "Generation2AExecutionManifest")
    assert hasattr(module, "compute_generation2a_execution_manifest_identity")


def test_generation2a_execution_manifest_is_frozen() -> None:
    module = _module()
    obj = manifest(module)

    with pytest.raises(FrozenInstanceError):
        obj.primary_outcome = "gross_price_return"


def test_generation2a_execution_manifest_requires_version_one() -> None:
    module = _module()

    with pytest.raises(ValueError):
        manifest(module, manifest_version=2)


def test_generation2a_execution_manifest_requires_git_commit() -> None:
    module = _module()

    with pytest.raises(ValueError):
        manifest(module, repository_commit="not-a-commit")


def test_generation2a_execution_manifest_requires_sha256_identities() -> None:
    module = _module()

    with pytest.raises(ValueError):
        manifest(module, design_identity="bad")

    with pytest.raises(ValueError):
        manifest(module, ledger_ingress_code_identity="bad")

    with pytest.raises(ValueError):
        manifest(module, normalized_evaluator_code_identity="bad")

    with pytest.raises(ValueError):
        manifest(module, batch_evaluator_code_identity="bad")


def test_generation2a_execution_manifest_requires_exact_family() -> None:
    module = _module()

    incomplete = ledger_identities(module)[:-1]

    with pytest.raises(ValueError):
        manifest(module, ledger_identities=incomplete)


def test_generation2a_execution_manifest_rejects_duplicate_family_member() -> None:
    module = _module()

    identities = ledger_identities(module)
    duplicate = identities[:-1] + (identities[0],)

    with pytest.raises(ValueError):
        manifest(module, ledger_identities=duplicate)


def test_generation2a_execution_manifest_freezes_primary_outcome() -> None:
    module = _module()

    with pytest.raises(ValueError):
        manifest(module, primary_outcome="gross_price_return")


def test_generation2a_execution_manifest_identity_is_deterministic() -> None:
    module = _module()

    first = module.compute_generation2a_execution_manifest_identity(
        manifest(module)
    )
    second = module.compute_generation2a_execution_manifest_identity(
        manifest(module)
    )

    assert first == second
    assert first.startswith("sha256:")
    assert len(first) == len("sha256:") + 64


def test_generation2a_execution_manifest_identity_changes_with_semantics() -> None:
    module = _module()

    first = module.compute_generation2a_execution_manifest_identity(
        manifest(module)
    )

    second = module.compute_generation2a_execution_manifest_identity(
        manifest(
            module,
            repository_commit="3" * 40,
        )
    )

    assert first != second
