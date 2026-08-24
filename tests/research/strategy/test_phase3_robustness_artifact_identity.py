from dataclasses import fields, is_dataclass


def test_phase3_robustness_artifact_identity_exists_as_frozen_dataclass() -> None:
    from src.research.strategy.phase3_robustness_artifact_identity import (
        Phase3RobustnessArtifactIdentity,
    )

    assert is_dataclass(Phase3RobustnessArtifactIdentity)
    assert Phase3RobustnessArtifactIdentity.__dataclass_params__.frozen is True
    assert tuple(
        field.name
        for field in fields(Phase3RobustnessArtifactIdentity)
    ) == (
        "artifact_identity",
    )


def test_phase3_robustness_artifact_identity_has_sha256_boundary() -> None:
    from src.research.strategy.phase3_robustness_artifact_identity import (
        Phase3RobustnessArtifactIdentity,
    )

    carrier = Phase3RobustnessArtifactIdentity(
        artifact_identity="sha256:" + "a" * 64,
    )

    assert carrier.artifact_identity.startswith("sha256:")
    assert len(carrier.artifact_identity) == len("sha256:") + 64


def test_phase3_robustness_artifact_identity_computes_deterministically() -> None:
    from src.research.strategy.phase3_robustness_artifact_identity import (
        compute_phase3_robustness_artifact_identity,
    )

    first = compute_phase3_robustness_artifact_identity(
        (
            ("summary.json", b'{"value":1}'),
            ("metrics.json", b'{"value":2}'),
        )
    )

    second = compute_phase3_robustness_artifact_identity(
        (
            ("metrics.json", b'{"value":2}'),
            ("summary.json", b'{"value":1}'),
        )
    )

    assert first == second
    assert first.startswith("sha256:")


def test_phase3_robustness_artifact_identity_rejects_invalid_inventory() -> None:
    from src.research.strategy.phase3_robustness_artifact_identity import (
        compute_phase3_robustness_artifact_identity,
    )

    try:
        compute_phase3_robustness_artifact_identity(())
    except ValueError:
        pass
    else:
        raise AssertionError("empty artifact inventory must fail")
