import importlib


MODULE = (
    "src.research.reporting.confirmation_release_package"
)


def test_confirmation_release_package_module_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "compute_confirmation_release_package_identity",
    )


def test_confirmation_release_package_identity_is_deterministic() -> None:
    module = importlib.import_module(MODULE)

    first = module.compute_confirmation_release_package_identity(
        release_execution_bridge_identity="sha256:" + "5" * 64,
        release_identity="sha256:" + "1" * 64,
        release_attestation_identity="sha256:" + "2" * 64,
        publication_identity="sha256:" + "3" * 64,
        result_identity="sha256:" + "4" * 64,
    )

    second = module.compute_confirmation_release_package_identity(
        release_execution_bridge_identity="sha256:" + "5" * 64,
        release_identity="sha256:" + "1" * 64,
        release_attestation_identity="sha256:" + "2" * 64,
        publication_identity="sha256:" + "3" * 64,
        result_identity="sha256:" + "4" * 64,
    )

    assert first == second


def test_confirmation_release_package_identity_changes_when_release_changes() -> None:
    module = importlib.import_module(MODULE)

    first = module.compute_confirmation_release_package_identity(
        release_execution_bridge_identity="sha256:" + "5" * 64,
        release_identity="sha256:" + "1" * 64,
        release_attestation_identity="sha256:" + "2" * 64,
        publication_identity="sha256:" + "3" * 64,
        result_identity="sha256:" + "4" * 64,
    )

    changed = module.compute_confirmation_release_package_identity(
        release_execution_bridge_identity="sha256:" + "5" * 64,
        release_identity="sha256:" + "5" * 64,
        release_attestation_identity="sha256:" + "2" * 64,
        publication_identity="sha256:" + "3" * 64,
        result_identity="sha256:" + "4" * 64,
    )

    assert first != changed


def test_confirmation_release_package_rejects_invalid_identity() -> None:
    module = importlib.import_module(MODULE)

    import pytest

    with pytest.raises(ValueError):
        module.compute_confirmation_release_package_identity(
            release_execution_bridge_identity="sha256:" + "5" * 64,
            release_identity="invalid",
            release_attestation_identity="sha256:" + "2" * 64,
            publication_identity="sha256:" + "3" * 64,
            result_identity="sha256:" + "4" * 64,
        )
