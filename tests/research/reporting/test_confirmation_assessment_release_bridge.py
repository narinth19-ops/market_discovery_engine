import importlib


def test_confirmation_assessment_release_bridge_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_bridge"
    )

    assert hasattr(
        module,
        "compute_confirmation_assessment_release_bridge_identity",
    )


def test_confirmation_assessment_release_bridge_identity_changes_when_source_changes() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_bridge"
    )

    first = (
        module.compute_confirmation_assessment_release_bridge_identity(
            assessment_release_identity="sha256:" + "1" * 64,
            release_attestation_identity="sha256:" + "2" * 64,
            publication_identity="sha256:" + "3" * 64,
            result_identity="sha256:" + "4" * 64,
        )
    )

    changed = (
        module.compute_confirmation_assessment_release_bridge_identity(
            assessment_release_identity="sha256:" + "9" * 64,
            release_attestation_identity="sha256:" + "2" * 64,
            publication_identity="sha256:" + "3" * 64,
            result_identity="sha256:" + "4" * 64,
        )
    )

    assert first != changed
