import importlib


def test_confirmation_analysis_release_bridge_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_release_package"
    )

    assert hasattr(
        module,
        "compute_confirmation_release_package_identity",
    )


def test_confirmation_analysis_release_identity_is_consumed_by_reporting_package() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_release_package"
    )

    package_identity = (
        module.compute_confirmation_release_package_identity(
            release_execution_bridge_identity="sha256:" + "5" * 64,
        release_identity="sha256:" + "1" * 64,
            release_attestation_identity="sha256:" + "2" * 64,
            publication_identity="sha256:" + "3" * 64,
            result_identity="sha256:" + "4" * 64,
        )
    )

    assert package_identity.startswith(
        "sha256:"
    )


def test_confirmation_analysis_release_identity_mutation_changes_package() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_release_package"
    )

    first = (
        module.compute_confirmation_release_package_identity(
            release_execution_bridge_identity="sha256:" + "5" * 64,
        release_identity="sha256:" + "1" * 64,
            release_attestation_identity="sha256:" + "2" * 64,
            publication_identity="sha256:" + "3" * 64,
            result_identity="sha256:" + "4" * 64,
        )
    )

    changed = (
        module.compute_confirmation_release_package_identity(
            release_execution_bridge_identity="sha256:" + "5" * 64,
            release_identity="sha256:" + "9" * 64,
            release_attestation_identity="sha256:" + "2" * 64,
            publication_identity="sha256:" + "3" * 64,
            result_identity="sha256:" + "4" * 64,
        )
    )

    assert first != changed
