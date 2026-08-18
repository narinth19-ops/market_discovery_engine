import importlib


def test_confirmation_assessment_release_bridge_verifier_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_bridge_verifier"
    )

    assert hasattr(
        module,
        "verify_confirmation_assessment_release_bridge_identity",
    )


def test_confirmation_assessment_release_bridge_verifier_accepts_valid_identity() -> None:
    bridge_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_bridge"
    )
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_bridge_verifier"
    )

    bridge = (
        bridge_module.ConfirmationAssessmentReleaseBridge(
            assessment_release_identity="sha256:" + "1" * 64,
            release_attestation_identity="sha256:" + "2" * 64,
            publication_identity="sha256:" + "3" * 64,
            result_identity="sha256:" + "4" * 64,
        )
    )

    verifier_module.verify_confirmation_assessment_release_bridge_identity(
        bridge_identity=bridge.bridge_identity,
        assessment_release_identity=(
            bridge.assessment_release_identity
        ),
        release_attestation_identity=(
            bridge.release_attestation_identity
        ),
        publication_identity=(
            bridge.publication_identity
        ),
        result_identity=(
            bridge.result_identity
        ),
    )


def test_confirmation_assessment_release_bridge_verifier_rejects_mutation() -> None:
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_bridge_verifier"
    )

    try:
        verifier_module.verify_confirmation_assessment_release_bridge_identity(
            bridge_identity="sha256:" + "9" * 64,
            assessment_release_identity="sha256:" + "1" * 64,
            release_attestation_identity="sha256:" + "2" * 64,
            publication_identity="sha256:" + "3" * 64,
            result_identity="sha256:" + "4" * 64,
        )
    except ValueError:
        return

    raise AssertionError(
        "mutated bridge identity must be rejected"
    )
