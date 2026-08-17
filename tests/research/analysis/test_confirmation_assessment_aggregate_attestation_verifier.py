import importlib


MODULE = (
    "src.research.analysis.confirmation_assessment_aggregate_attestation_verifier"
)


def test_confirmation_assessment_aggregate_attestation_verifier_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "verify_confirmation_assessment_aggregate_attestation_identity",
    )


def test_confirmation_assessment_aggregate_attestation_identity_is_valid() -> None:
    module = importlib.import_module(MODULE)

    aggregate_identity = (
        "sha256:"
        "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
        "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    )

    publication_identity = (
        "sha256:"
        "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
        "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
    )

    attestation_identity = (
        module.compute_confirmation_assessment_aggregate_attestation_identity(
            aggregate_identity=aggregate_identity,
            publication_identity=publication_identity,
        )
    )

    assert (
        module.verify_confirmation_assessment_aggregate_attestation_identity(
            attestation_identity=attestation_identity,
            aggregate_identity=aggregate_identity,
            publication_identity=publication_identity,
        )
        == attestation_identity
    )


def test_confirmation_assessment_aggregate_attestation_identity_rejects_mutation() -> None:
    module = importlib.import_module(MODULE)

    try:
        module.verify_confirmation_assessment_aggregate_attestation_identity(
            attestation_identity=(
                "sha256:"
                "dddddddddddddddddddddddddddddddd"
                "dddddddddddddddddddddddddddddddd"
            ),
            aggregate_identity=(
                "sha256:"
                "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
                "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
            ),
            publication_identity=(
                "sha256:"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
            ),
        )
    except ValueError:
        return

    raise AssertionError(
        "mutated aggregate attestation identity must be rejected"
    )
