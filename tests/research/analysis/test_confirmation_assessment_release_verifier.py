import importlib


MODULE = (
    "src.research.analysis.confirmation_assessment_release"
)


def test_confirmation_assessment_release_verifier_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "verify_confirmation_assessment_release",
    )


def test_confirmation_assessment_release_verifier_accepts_valid_release() -> None:
    module = importlib.import_module(MODULE)

    aggregate_identity = "sha256:" + "a" * 64
    aggregate_attestation_identity = "sha256:" + "b" * 64
    publication_identity = "sha256:" + "c" * 64

    release = module.ConfirmationAssessmentRelease(
        release_identity=(
            module.compute_confirmation_assessment_release_identity(
                aggregate_identity=aggregate_identity,
                aggregate_attestation_identity=(
                    aggregate_attestation_identity
                ),
                publication_identity=publication_identity,
            )
        ),
        aggregate_identity=aggregate_identity,
        aggregate_attestation_identity=(
            aggregate_attestation_identity
        ),
        publication_identity=publication_identity,
    )

    assert (
        module.verify_confirmation_assessment_release(
            release
        )
        is release
    )


def test_confirmation_assessment_release_verifier_rejects_identity_mutation() -> None:
    module = importlib.import_module(MODULE)

    release = module.ConfirmationAssessmentRelease(
        release_identity="sha256:" + "d" * 64,
        aggregate_identity="sha256:" + "a" * 64,
        aggregate_attestation_identity="sha256:" + "b" * 64,
        publication_identity="sha256:" + "c" * 64,
    )

    try:
        module.verify_confirmation_assessment_release(
            release
        )
    except ValueError:
        return

    raise AssertionError(
        "mutated release identity must be rejected"
    )
