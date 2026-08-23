from __future__ import annotations

from pathlib import Path

import pytest


def test_confirmation_publication_execution_rejects_invalid_execution_package_identity(
    tmp_path: Path,
) -> None:
    from src.research.reporting.confirmation_execution_package import (
        ConfirmationExecutionPackage,
    )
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
        },
    )

    boundary = ConfirmationPublicationMaterializationBoundary(
        materializer=materializer,
    )

    class RecordingBridge(
        ConfirmationPublicationExecutionMaterializationBridge
    ):
        def execute(self, execution_package):
            return ("result.json",)

    authority = ConfirmationPublicationAuthority(
        publication_package_identity="sha256:" + "1" * 64,
        publication_chain_identity="sha256:" + "2" * 64,
        artifact_attestation_identity="sha256:" + "3" * 64,
    )

    execution = ConfirmationExecutionPackage(
        candidate_manifest_identity="sha256:" + "1" * 64,
        execution_contract_identity="sha256:" + "2" * 64,
        future_input_identity="sha256:" + "3" * 64,
        execution_boundary_identity="sha256:" + "4" * 64,
        execution_identity="sha256:" + "5" * 64,
        result_identity="sha256:" + "6" * 64,
    )

    object.__setattr__(
        execution,
        "package_identity",
        "sha256:" + "0" * 64,
    )

    runner = ConfirmationPublicationExecution(
        authority=authority,
        output_dir=tmp_path,
        artifact_names=("result.json",),
        materialization_bridge=RecordingBridge(
            materialization_boundary=boundary,
        ),
    )

    with pytest.raises(ValueError):
        runner.execute(execution)
