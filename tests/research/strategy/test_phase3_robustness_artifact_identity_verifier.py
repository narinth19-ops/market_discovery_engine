from src.research.strategy.phase3_robustness_artifact_identity import (
    compute_phase3_robustness_artifact_identity,
)


def test_phase3_robustness_artifact_identity_verifier_exists() -> None:
    from src.research.strategy.phase3_robustness_artifact_identity_verifier import (
        verify_phase3_robustness_artifact_identity,
    )

    assert callable(
        verify_phase3_robustness_artifact_identity
    )


def test_phase3_robustness_artifact_identity_verifier_accepts_matching_identity() -> None:
    from src.research.strategy.phase3_robustness_artifact_identity_verifier import (
        verify_phase3_robustness_artifact_identity,
    )

    artifacts = (
        ("summary.json", b'{"value":1}'),
    )

    identity = compute_phase3_robustness_artifact_identity(
        artifacts
    )

    assert (
        verify_phase3_robustness_artifact_identity(
            artifacts,
            identity,
        )
        is True
    )


def test_phase3_robustness_artifact_identity_verifier_rejects_mismatch() -> None:
    from src.research.strategy.phase3_robustness_artifact_identity_verifier import (
        verify_phase3_robustness_artifact_identity,
    )

    assert (
        verify_phase3_robustness_artifact_identity(
            (
                ("summary.json", b'{"value":1}'),
            ),
            "sha256:" + "0" * 64,
        )
        is False
    )


def test_phase3_robustness_artifact_identity_verifier_rejects_malformed_identity() -> None:
    from src.research.strategy.phase3_robustness_artifact_identity_verifier import (
        verify_phase3_robustness_artifact_identity,
    )

    assert (
        verify_phase3_robustness_artifact_identity(
            (
                ("summary.json", b'{"value":1}'),
            ),
            "invalid",
        )
        is False
    )
