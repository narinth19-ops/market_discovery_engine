import importlib


MODULE = (
    "src.research.analysis.confirmation_assessment_aggregate"
)


def test_confirmation_assessment_aggregate_module_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "ConfirmationAssessmentAggregate",
    )


def test_confirmation_assessment_aggregate_identity_is_deterministic() -> None:
    module = importlib.import_module(MODULE)

    first = (
        module.compute_confirmation_assessment_aggregate_identity(
            confirmation_result_identity=(
                "sha256:"
                "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
                "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
            ),
            assessment_identity=(
                "sha256:"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
            ),
            assessment_registry_identity=(
                "sha256:"
                "cccccccccccccccccccccccccccccccc"
                "cccccccccccccccccccccccccccccccc"
            ),
            assessment_attestation_identity=(
                "sha256:"
                "dddddddddddddddddddddddddddddddd"
                "dddddddddddddddddddddddddddddddd"
            ),
            assessment_publication_identity=(
                "sha256:"
                "eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee"
                "eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee"
            ),
        )
    )

    second = (
        module.compute_confirmation_assessment_aggregate_identity(
            confirmation_result_identity=(
                "sha256:"
                "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
                "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
            ),
            assessment_identity=(
                "sha256:"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
            ),
            assessment_registry_identity=(
                "sha256:"
                "cccccccccccccccccccccccccccccccc"
                "cccccccccccccccccccccccccccccccc"
            ),
            assessment_attestation_identity=(
                "sha256:"
                "dddddddddddddddddddddddddddddddd"
                "dddddddddddddddddddddddddddddddd"
            ),
            assessment_publication_identity=(
                "sha256:"
                "eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee"
                "eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee"
            ),
        )
    )

    assert first == second


def test_confirmation_assessment_aggregate_identity_changes_when_publication_changes() -> None:
    module = importlib.import_module(MODULE)

    first = (
        module.compute_confirmation_assessment_aggregate_identity(
            confirmation_result_identity="sha256:" + "a" * 64,
            assessment_identity="sha256:" + "b" * 64,
            assessment_registry_identity="sha256:" + "c" * 64,
            assessment_attestation_identity="sha256:" + "d" * 64,
            assessment_publication_identity="sha256:" + "e" * 64,
        )
    )

    changed = (
        module.compute_confirmation_assessment_aggregate_identity(
            confirmation_result_identity="sha256:" + "a" * 64,
            assessment_identity="sha256:" + "b" * 64,
            assessment_registry_identity="sha256:" + "c" * 64,
            assessment_attestation_identity="sha256:" + "d" * 64,
            assessment_publication_identity="sha256:" + "f" * 64,
        )
    )

    assert first != changed
