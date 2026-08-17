import importlib


MODULE = (
    "src.research.analysis.confirmation_assessment_attestation_verifier"
)


def test_confirmation_assessment_attestation_verifier_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "verify_confirmation_assessment_attestation_identity",
    )


def test_confirmation_assessment_attestation_identity_is_valid() -> None:
    module = importlib.import_module(MODULE)

    identity = (
        module.compute_confirmation_assessment_attestation_identity(
            registry_identity=(
                "sha256:"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
            ),
            execution_identity=(
                "sha256:"
                "cccccccccccccccccccccccccccccccc"
                "cccccccccccccccccccccccccccccccc"
            ),
        )
    )

    assert (
        module.verify_confirmation_assessment_attestation_identity(
            attestation_identity=identity,
            registry_identity=(
                "sha256:"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
            ),
            execution_identity=(
                "sha256:"
                "cccccccccccccccccccccccccccccccc"
                "cccccccccccccccccccccccccccccccc"
            ),
        )
        == identity
    )


def test_confirmation_assessment_attestation_identity_rejects_mutation() -> None:
    module = importlib.import_module(MODULE)

    try:
        module.verify_confirmation_assessment_attestation_identity(
            attestation_identity=(
                "sha256:"
                "dddddddddddddddddddddddddddddddd"
                "dddddddddddddddddddddddddddddddd"
            ),
            registry_identity=(
                "sha256:"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
            ),
            execution_identity=(
                "sha256:"
                "cccccccccccccccccccccccccccccccc"
                "cccccccccccccccccccccccccccccccc"
            ),
        )
    except ValueError:
        return

    raise AssertionError(
        "mutated attestation identity must be rejected"
    )
