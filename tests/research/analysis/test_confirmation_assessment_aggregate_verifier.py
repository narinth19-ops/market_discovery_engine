import importlib


MODULE = (
    "src.research.analysis.confirmation_assessment_aggregate"
)


def test_confirmation_assessment_aggregate_verifier_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "verify_confirmation_assessment_aggregate",
    )


def test_confirmation_assessment_aggregate_verifier_accepts_valid_aggregate() -> None:
    module = importlib.import_module(MODULE)

    confirmation_result_identity = (
        "sha256:"
        "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
        "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    )
    assessment_identity = (
        "sha256:"
        "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
        "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
    )
    registry_identity = (
        "sha256:"
        "cccccccccccccccccccccccccccccccc"
        "cccccccccccccccccccccccccccccccc"
    )
    attestation_identity = (
        "sha256:"
        "dddddddddddddddddddddddddddddddd"
        "dddddddddddddddddddddddddddddddd"
    )
    publication_identity = (
        "sha256:"
        "eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee"
        "eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee"
    )

    aggregate = module.ConfirmationAssessmentAggregate(
        aggregate_identity=(
            module.compute_confirmation_assessment_aggregate_identity(
                confirmation_result_identity=confirmation_result_identity,
                assessment_identity=assessment_identity,
                assessment_registry_identity=registry_identity,
                assessment_attestation_identity=attestation_identity,
                assessment_publication_identity=publication_identity,
            )
        ),
        confirmation_result_identity=confirmation_result_identity,
        assessment_identity=assessment_identity,
        assessment_registry_identity=registry_identity,
        assessment_attestation_identity=attestation_identity,
        assessment_publication_identity=publication_identity,
    )

    assert (
        module.verify_confirmation_assessment_aggregate(
            aggregate
        )
        is aggregate
    )


def test_confirmation_assessment_aggregate_verifier_rejects_identity_mutation() -> None:
    module = importlib.import_module(MODULE)

    aggregate = module.ConfirmationAssessmentAggregate(
        aggregate_identity=(
            "sha256:"
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
        ),
        confirmation_result_identity="sha256:" + "b" * 64,
        assessment_identity="sha256:" + "c" * 64,
        assessment_registry_identity="sha256:" + "d" * 64,
        assessment_attestation_identity="sha256:" + "e" * 64,
        assessment_publication_identity="sha256:" + "f" * 64,
    )

    try:
        module.verify_confirmation_assessment_aggregate(
            aggregate
        )
    except ValueError:
        return

    raise AssertionError(
        "mutated aggregate identity must be rejected"
    )
