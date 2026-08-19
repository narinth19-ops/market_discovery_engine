from __future__ import annotations

import pytest


def test_confirmation_publication_execution_requires_execution_package() -> None:
    from src.research.reporting.confirmation_publication_execution import (
        ConfirmationPublicationExecution,
    )

    assert hasattr(
        ConfirmationPublicationExecution,
        "execute",
    )


def test_confirmation_publication_execution_execute_rejects_invalid_package() -> None:
    from pathlib import Path

    from src.research.reporting.confirmation_publication_execution import (
        ConfirmationPublicationExecution,
    )

    from src.research.reporting.confirmation_publication_authority import (
        ConfirmationPublicationAuthority,
    )

    from src.research.reporting.confirmation_publication_execution_materialization_bridge import (
        ConfirmationPublicationExecutionMaterializationBridge,
    )

    from src.research.reporting.confirmation_publication_materialization_boundary import (
        ConfirmationPublicationMaterializationBoundary,
    )

    from src.research.reporting.confirmation_publication_artifact_materializer import (
        ConfirmationPublicationArtifactMaterializer,
    )

    materializer = ConfirmationPublicationArtifactMaterializer(
        artifacts={
            "result.json": b"{}",
        }
    )

    boundary = ConfirmationPublicationMaterializationBoundary(
        materializer=materializer,
    )

    bridge = ConfirmationPublicationExecutionMaterializationBridge(
        materialization_boundary=boundary,
    )

    called = {"value": False}

    def _materialize(value):
        called["value"] = True
        return ()

    object.__setattr__(
        materializer,
        "materialize",
        _materialize,
    )

    execution = ConfirmationPublicationExecution(
        authority=ConfirmationPublicationAuthority(
            publication_package_identity="sha256:" + "1" * 64,
            publication_chain_identity="sha256:" + "2" * 64,
            artifact_attestation_identity="sha256:" + "3" * 64,
        ),
        output_dir=Path("unused"),
        artifact_names=("result.json",),
        materialization_bridge=bridge,
    )

    with pytest.raises(TypeError):
        execution.execute(
            object(),
        )



def test_confirmation_publication_execution_validates_package_before_bridge() -> None:
    from pathlib import Path

    import pytest

    from src.research.reporting.confirmation_publication_execution import (
        ConfirmationPublicationExecution,
    )
    from src.research.reporting.confirmation_publication_authority import (
        ConfirmationPublicationAuthority,
    )
    from src.research.reporting.confirmation_publication_artifact_materializer import (
        ConfirmationPublicationArtifactMaterializer,
    )
    from src.research.reporting.confirmation_publication_materialization_boundary import (
        ConfirmationPublicationMaterializationBoundary,
    )
    from src.research.reporting.confirmation_publication_execution_materialization_bridge import (
        ConfirmationPublicationExecutionMaterializationBridge,
    )

    materializer = ConfirmationPublicationArtifactMaterializer(
        artifacts={
            "result.json": b"{}",
        }
    )

    boundary = ConfirmationPublicationMaterializationBoundary(
        materializer=materializer,
    )

    bridge = ConfirmationPublicationExecutionMaterializationBridge(
        materialization_boundary=boundary,
    )

    called = {"value": False}

    def _materialize(value):
        called["value"] = True
        return ()

    object.__setattr__(
        materializer,
        "materialize",
        _materialize,
    )

    execution = ConfirmationPublicationExecution(
        authority=ConfirmationPublicationAuthority(
            publication_package_identity="sha256:" + "1" * 64,
            publication_chain_identity="sha256:" + "2" * 64,
            artifact_attestation_identity="sha256:" + "3" * 64,
        ),
        output_dir=Path("unused"),
        artifact_names=("result.json",),
        materialization_bridge=bridge,
    )

    from src.research.reporting.confirmation_execution_package import (
        ConfirmationExecutionPackage,
    )

    package = ConfirmationExecutionPackage(
        candidate_manifest_identity="sha256:" + "1" * 64,
        execution_contract_identity="sha256:" + "2" * 64,
        execution_identity="sha256:" + "3" * 64,
        future_input_identity="sha256:" + "4" * 64,
        execution_boundary_identity="sha256:" + "5" * 64,
        result_identity="sha256:" + "6" * 64,
    )

    execution.execute(package)

    assert called["value"] is True
