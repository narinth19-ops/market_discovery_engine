import importlib


MODULE = (
    "src.research.analysis.confirmation_assessment_release_attestation"
)


def test_confirmation_assessment_release_attestation_module_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "compute_confirmation_assessment_release_attestation_identity",
    )


def test_confirmation_assessment_release_attestation_identity_is_deterministic() -> None:
    module = importlib.import_module(MODULE)

    first = (
        module.compute_confirmation_assessment_release_attestation_identity(
            release_identity=(
                "sha256:"
                "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
                "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
            ),
            aggregate_attestation_identity=(
                "sha256:"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
            ),
        )
    )

    second = (
        module.compute_confirmation_assessment_release_attestation_identity(
            release_identity=(
                "sha256:"
                "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
                "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
            ),
            aggregate_attestation_identity=(
                "sha256:"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
            ),
        )
    )

    assert first == second


def test_confirmation_assessment_release_attestation_identity_changes_when_release_changes() -> None:
    module = importlib.import_module(MODULE)

    first = (
        module.compute_confirmation_assessment_release_attestation_identity(
            release_identity=(
                "sha256:"
                "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
                "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
            ),
            aggregate_attestation_identity=(
                "sha256:"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
            ),
        )
    )

    changed = (
        module.compute_confirmation_assessment_release_attestation_identity(
            release_identity=(
                "sha256:"
                "cccccccccccccccccccccccccccccccc"
                "cccccccccccccccccccccccccccccccc"
            ),
            aggregate_attestation_identity=(
                "sha256:"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
            ),
        )
    )

    assert first != changed
