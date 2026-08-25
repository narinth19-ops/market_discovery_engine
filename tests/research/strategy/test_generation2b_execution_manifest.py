from dataclasses import FrozenInstanceError
import hashlib
import json

import pytest


G2A_RESULT_IDENTITY = (
    "sha256:"
    "6f3fe56780e5b203bf7bc7034561859d961bede85a342ce871b38a6cbf4517e9"
)

FROZEN_FAMILY = (
    "STRAT_G1_0001_V1",
    "STRAT_G1_0013_V1",
    "STRAT_G1_0002_V1",
    "STRAT_G1_0016_V1",
    "STRAT_G1_0019_V1",
    "STRAT_G1_0024_V1",
    "STRAT_G1_0027_V1",
    "STRAT_G1_0023_V1",
    "STRAT_G1_0022_V1",
)


def _module():
    from src.research.strategy import generation2b_execution_manifest

    return generation2b_execution_manifest


def _sha256(value: str) -> str:
    return "sha256:" + hashlib.sha256(value.encode("utf-8")).hexdigest()


def _manifest(module, **overrides):
    values = {
        "manifest_version": 1,
        "generation2a_normalized_result_identity": G2A_RESULT_IDENTITY,
        "strategy_hypothesis_ids": FROZEN_FAMILY,
        "target_risk_fraction": "0.001",
        "sizing_evaluator_code_identity": _sha256("sizing-evaluator"),
        "batch_evaluator_code_identity": _sha256("batch-evaluator"),
        "reconciliation_code_identity": _sha256("reconciliation"),
        "repository_commit": "4d2664a5c04e1134cf4c14985ee30c580fa056b6",
        "execution_status": "AUTHORIZED_NOT_EXECUTED",
    }
    values.update(overrides)
    return module.Generation2BExecutionManifest(**values)


def test_generation2b_execution_manifest_surface_exists():
    module = _module()

    assert module.Generation2BExecutionManifest is not None
    assert module.compute_generation2b_execution_manifest_identity is not None


def test_manifest_freezes_g2a_result_authority():
    module = _module()
    manifest = _manifest(module)

    assert (
        manifest.generation2a_normalized_result_identity
        == G2A_RESULT_IDENTITY
    )


def test_manifest_requires_complete_frozen_family():
    module = _module()

    with pytest.raises(ValueError):
        _manifest(
            module,
            strategy_hypothesis_ids=FROZEN_FAMILY[:-1],
        )


def test_manifest_rejects_unknown_strategy():
    module = _module()

    with pytest.raises(ValueError):
        _manifest(
            module,
            strategy_hypothesis_ids=FROZEN_FAMILY[:-1] + ("UNKNOWN",),
        )


def test_manifest_preserves_frozen_family_order():
    module = _module()

    with pytest.raises(ValueError):
        _manifest(
            module,
            strategy_hypothesis_ids=tuple(reversed(FROZEN_FAMILY)),
        )


def test_target_risk_fraction_is_frozen():
    module = _module()

    assert _manifest(module).target_risk_fraction == "0.001"

    with pytest.raises(ValueError):
        _manifest(module, target_risk_fraction="0.002")


def test_execution_status_is_pre_execution_only():
    module = _module()

    assert (
        _manifest(module).execution_status
        == "AUTHORIZED_NOT_EXECUTED"
    )

    with pytest.raises(ValueError):
        _manifest(module, execution_status="EXECUTED")


@pytest.mark.parametrize(
    "field",
    (
        "generation2a_normalized_result_identity",
        "sizing_evaluator_code_identity",
        "batch_evaluator_code_identity",
        "reconciliation_code_identity",
    ),
)
def test_identity_fields_require_sha256(field):
    module = _module()

    with pytest.raises(ValueError):
        _manifest(module, **{field: "not-a-sha256"})


def test_manifest_identity_is_canonical_sha256():
    module = _module()
    manifest = _manifest(module)

    identity = (
        module.compute_generation2b_execution_manifest_identity(
            manifest
        )
    )

    preimage = {
        "batch_evaluator_code_identity":
            manifest.batch_evaluator_code_identity,
        "execution_status":
            manifest.execution_status,
        "generation2a_normalized_result_identity":
            manifest.generation2a_normalized_result_identity,
        "manifest_version":
            manifest.manifest_version,
        "reconciliation_code_identity":
            manifest.reconciliation_code_identity,
        "repository_commit":
            manifest.repository_commit,
        "sizing_evaluator_code_identity":
            manifest.sizing_evaluator_code_identity,
        "strategy_hypothesis_ids":
            list(manifest.strategy_hypothesis_ids),
        "target_risk_fraction":
            manifest.target_risk_fraction,
    }

    expected = "sha256:" + hashlib.sha256(
        json.dumps(
            preimage,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
        ).encode("utf-8")
    ).hexdigest()

    assert identity == expected


def test_manifest_identity_changes_when_authority_changes():
    module = _module()

    first = _manifest(module)
    second = _manifest(
        module,
        repository_commit="a" * 40,
    )

    assert (
        module.compute_generation2b_execution_manifest_identity(first)
        !=
        module.compute_generation2b_execution_manifest_identity(second)
    )


def test_manifest_is_immutable():
    module = _module()
    manifest = _manifest(module)

    with pytest.raises(FrozenInstanceError):
        manifest.execution_status = "EXECUTED"
