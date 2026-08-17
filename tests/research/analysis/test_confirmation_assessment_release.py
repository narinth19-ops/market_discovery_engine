import importlib


MODULE = (
    "src.research.analysis.confirmation_assessment_release"
)


def test_confirmation_assessment_release_module_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "ConfirmationAssessmentRelease",
    )


def test_confirmation_assessment_release_identity_is_deterministic() -> None:
    module = importlib.import_module(MODULE)

    first = module.compute_confirmation_assessment_release_identity(
        aggregate_identity="sha256:" + "a" * 64,
        aggregate_attestation_identity="sha256:" + "b" * 64,
        publication_identity="sha256:" + "c" * 64,
    )

    second = module.compute_confirmation_assessment_release_identity(
        aggregate_identity="sha256:" + "a" * 64,
        aggregate_attestation_identity="sha256:" + "b" * 64,
        publication_identity="sha256:" + "c" * 64,
    )

    assert first == second


def test_confirmation_assessment_release_identity_changes_when_publication_changes() -> None:
    module = importlib.import_module(MODULE)

    first = module.compute_confirmation_assessment_release_identity(
        aggregate_identity="sha256:" + "a" * 64,
        aggregate_attestation_identity="sha256:" + "b" * 64,
        publication_identity="sha256:" + "c" * 64,
    )

    changed = module.compute_confirmation_assessment_release_identity(
        aggregate_identity="sha256:" + "a" * 64,
        aggregate_attestation_identity="sha256:" + "b" * 64,
        publication_identity="sha256:" + "d" * 64,
    )

    assert first != changed
