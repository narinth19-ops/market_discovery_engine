import importlib
import pytest


def test_confirmation_publication_artifact_identity_carrier_exists():
    module = importlib.import_module(
        "src.research.reporting.confirmation_publication_artifact_identity"
    )

    assert hasattr(
        module,
        "ConfirmationPublicationArtifactIdentity",
    )


def test_artifact_identity_is_derived_from_materialized_artifacts():
    module = importlib.import_module(
        "src.research.reporting.confirmation_publication_artifact_identity"
    )

    first = module.ConfirmationPublicationArtifactIdentity(
        artifacts={
            "report.json": b"alpha",
        }
    )

    second = module.ConfirmationPublicationArtifactIdentity(
        artifacts={
            "report.json": b"alpha",
        }
    )

    changed = module.ConfirmationPublicationArtifactIdentity(
        artifacts={
            "report.json": b"beta",
        }
    )

    assert (
        first.artifact_identity
        == second.artifact_identity
    )

    assert (
        first.artifact_identity
        != changed.artifact_identity
    )


def test_artifact_bridge_requires_artifact_identity_carrier():
    bridge_module = importlib.import_module(
        "src.research.reporting.confirmation_publication_artifact_bridge"
    )

    with pytest.raises(TypeError):
        bridge_module.ConfirmationPublicationArtifactBridge(
            artifact_identity="sha256:" + "1" * 64
        )
