import importlib


MODULE = (
    "src.research.reporting.confirmation_artifact_attestation"
)


def test_confirmation_artifact_attestation_module_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "ConfirmationArtifactAttestation",
    )


def test_confirmation_artifact_attestation_binds_artifact_inputs() -> None:
    module = importlib.import_module(MODULE)

    attestation = module.ConfirmationArtifactAttestation(
        artifact_identity="sha256:" + "1" * 64,
        publication_artifact_bridge_identity="sha256:" + "2" * 64,
        publication_chain_identity="sha256:" + "3" * 64,
        release_identity="sha256:" + "4" * 64,
        result_identity="sha256:" + "5" * 64,
    )

    assert attestation.artifact_identity == (
        "sha256:" + "1" * 64
    )

    assert attestation.publication_artifact_bridge_identity == (
        "sha256:" + "2" * 64
    )

    assert attestation.publication_chain_identity == (
        "sha256:" + "3" * 64
    )

    assert attestation.release_identity == (
        "sha256:" + "4" * 64
    )

    assert attestation.result_identity == (
        "sha256:" + "5" * 64
    )


def test_confirmation_artifact_attestation_identity_changes_when_artifact_changes() -> None:
    module = importlib.import_module(MODULE)

    first = module.ConfirmationArtifactAttestation(
        artifact_identity="sha256:" + "1" * 64,
        publication_artifact_bridge_identity="sha256:" + "2" * 64,
        publication_chain_identity="sha256:" + "3" * 64,
        release_identity="sha256:" + "4" * 64,
        result_identity="sha256:" + "5" * 64,
    )

    changed = module.ConfirmationArtifactAttestation(
        artifact_identity="sha256:" + "9" * 64,
        publication_artifact_bridge_identity="sha256:" + "2" * 64,
        publication_chain_identity="sha256:" + "3" * 64,
        release_identity="sha256:" + "4" * 64,
        result_identity="sha256:" + "5" * 64,
    )

    assert (
        first.attestation_identity
        != changed.attestation_identity
    )


def test_confirmation_artifact_attestation_identity_is_deterministic() -> None:
    module = importlib.import_module(MODULE)

    first = module.ConfirmationArtifactAttestation(
        artifact_identity="sha256:" + "1" * 64,
        publication_artifact_bridge_identity="sha256:" + "2" * 64,
        publication_chain_identity="sha256:" + "3" * 64,
        release_identity="sha256:" + "4" * 64,
        result_identity="sha256:" + "5" * 64,
    )

    second = module.ConfirmationArtifactAttestation(
        artifact_identity="sha256:" + "1" * 64,
        publication_artifact_bridge_identity="sha256:" + "2" * 64,
        publication_chain_identity="sha256:" + "3" * 64,
        release_identity="sha256:" + "4" * 64,
        result_identity="sha256:" + "5" * 64,
    )

    assert (
        first.attestation_identity
        == second.attestation_identity
    )


def test_confirmation_artifact_attestation_rejects_invalid_identity() -> None:
    module = importlib.import_module(MODULE)

    import pytest

    with pytest.raises(ValueError):
        module.ConfirmationArtifactAttestation(
            artifact_identity="invalid",
            publication_artifact_bridge_identity="sha256:" + "2" * 64,
            publication_chain_identity="sha256:" + "3" * 64,
            release_identity="sha256:" + "4" * 64,
            result_identity="sha256:" + "5" * 64,
        )
