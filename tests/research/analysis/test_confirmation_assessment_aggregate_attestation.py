import importlib


MODULE = (
    "src.research.analysis.confirmation_assessment_aggregate_attestation"
)


def test_confirmation_assessment_aggregate_attestation_module_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "ConfirmationAssessmentAggregateAttestation",
    )


def test_confirmation_assessment_aggregate_attestation_identity_is_deterministic() -> None:
    module = importlib.import_module(MODULE)

    first = module.compute_confirmation_assessment_aggregate_attestation_identity(
        aggregate_identity="sha256:" + "a" * 64,
        assessment_registry_identity="sha256:" + "b" * 64,
        assessment_publication_identity="sha256:" + "c" * 64,
    )

    second = module.compute_confirmation_assessment_aggregate_attestation_identity(
        aggregate_identity="sha256:" + "a" * 64,
        assessment_registry_identity="sha256:" + "b" * 64,
        assessment_publication_identity="sha256:" + "c" * 64,
    )

    assert first == second


def test_confirmation_assessment_aggregate_attestation_identity_changes_when_publication_changes() -> None:
    module = importlib.import_module(MODULE)

    first = module.compute_confirmation_assessment_aggregate_attestation_identity(
        aggregate_identity="sha256:" + "a" * 64,
        assessment_registry_identity="sha256:" + "b" * 64,
        assessment_publication_identity="sha256:" + "c" * 64,
    )

    changed = module.compute_confirmation_assessment_aggregate_attestation_identity(
        aggregate_identity="sha256:" + "a" * 64,
        assessment_registry_identity="sha256:" + "b" * 64,
        assessment_publication_identity="sha256:" + "d" * 64,
    )

    assert first != changed
