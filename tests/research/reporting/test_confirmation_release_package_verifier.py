import importlib


MODULE = (
    "src.research.reporting.confirmation_release_package_verifier"
)


def test_confirmation_release_package_verifier_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "verify_confirmation_release_package_identity",
    )


def test_confirmation_release_package_verifier_accepts_valid_identity() -> None:
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_release_package"
    )

    module = importlib.import_module(MODULE)

    package_identity = (
        identity_module.compute_confirmation_release_package_identity(
            release_execution_bridge_identity="sha256:" + "5" * 64,
        release_identity="sha256:" + "1" * 64,
            release_attestation_identity="sha256:" + "2" * 64,
            publication_identity="sha256:" + "3" * 64,
            result_identity="sha256:" + "4" * 64,
        )
    )

    module.verify_confirmation_release_package_identity(
        package_identity=package_identity,
        release_execution_bridge_identity="sha256:" + "5" * 64,
        release_identity="sha256:" + "1" * 64,
        release_attestation_identity="sha256:" + "2" * 64,
        publication_identity="sha256:" + "3" * 64,
        result_identity="sha256:" + "4" * 64,
    )


def test_confirmation_release_package_verifier_rejects_identity_mutation() -> None:
    module = importlib.import_module(MODULE)

    try:
        module.verify_confirmation_release_package_identity(
            package_identity="sha256:" + "9" * 64,
            release_execution_bridge_identity="sha256:" + "5" * 64,
        release_identity="sha256:" + "1" * 64,
            release_attestation_identity="sha256:" + "2" * 64,
            publication_identity="sha256:" + "3" * 64,
            result_identity="sha256:" + "4" * 64,
        )
    except ValueError:
        return

    raise AssertionError(
        "mutation must be rejected"
    )
