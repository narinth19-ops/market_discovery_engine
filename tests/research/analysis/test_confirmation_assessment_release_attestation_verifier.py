import importlib


MODULE = (
    "src.research.analysis.confirmation_assessment_release_attestation_verifier"
)


def test_confirmation_assessment_release_attestation_verifier_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "verify_confirmation_assessment_release_attestation_identity",
    )


def test_confirmation_assessment_release_attestation_identity_is_valid() -> None:
    module = importlib.import_module(MODULE)

    release_identity = (
        "sha256:"
        "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
        "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    )

    aggregate_attestation_identity = (
        "sha256:"
        "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
        "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
    )

    attestation_identity = (
        module.compute_confirmation_assessment_release_attestation_identity(
            release_identity=release_identity,
            aggregate_attestation_identity=(
                aggregate_attestation_identity
            ),
        )
    )

    assert (
        module.verify_confirmation_assessment_release_attestation_identity(
            attestation_identity=attestation_identity,
            release_identity=release_identity,
            aggregate_attestation_identity=(
                aggregate_attestation_identity
            ),
        )
        == attestation_identity
    )


def test_confirmation_assessment_release_attestation_identity_rejects_mutation() -> None:
    module = importlib.import_module(MODULE)

    release_identity = (
        "sha256:"
        "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
        "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    )

    aggregate_attestation_identity = (
        "sha256:"
        "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
        "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
    )

    try:
        module.verify_confirmation_assessment_release_attestation_identity(
            attestation_identity=(
                "sha256:"
                "dddddddddddddddddddddddddddddddd"
                "dddddddddddddddddddddddddddddddd"
            ),
            release_identity=release_identity,
            aggregate_attestation_identity=(
                aggregate_attestation_identity
            ),
        )
    except ValueError:
        return

    raise AssertionError(
        "mutated release attestation identity must be rejected"
    )
