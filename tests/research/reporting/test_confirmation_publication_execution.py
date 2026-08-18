from __future__ import annotations

from pathlib import Path

import pytest

from src.research.reporting.confirmation_publication_authority import (
    ConfirmationPublicationAuthority,
)


def _authority() -> ConfirmationPublicationAuthority:
    return ConfirmationPublicationAuthority(
        publication_package_identity="sha256:" + "1" * 64,
        publication_chain_identity="sha256:" + "2" * 64,
        artifact_attestation_identity="sha256:" + "3" * 64,
    )


def _bridge():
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
            "artifact.txt": b"payload",
        },
    )

    boundary = ConfirmationPublicationMaterializationBoundary(
        materializer=materializer,
    )

    return ConfirmationPublicationExecutionMaterializationBridge(
        materialization_boundary=boundary,
    )


def test_confirmation_publication_execution_module_exists() -> None:
    from src.research.reporting.confirmation_publication_execution import (
        ConfirmationPublicationExecution,
    )

    assert ConfirmationPublicationExecution is not None


def test_confirmation_publication_execution_requires_authority() -> None:
    from src.research.reporting.confirmation_publication_execution import (
        ConfirmationPublicationExecution,
    )

    with pytest.raises(ValueError):
        ConfirmationPublicationExecution(
            authority=None,
            output_dir=Path("unused"),
            artifact_names=("artifact.txt",),
            materialization_bridge=_bridge(),
        )


def test_confirmation_publication_execution_accepts_valid_boundary() -> None:
    from src.research.reporting.confirmation_publication_execution import (
        ConfirmationPublicationExecution,
    )

    execution = ConfirmationPublicationExecution(
        authority=_authority(),
        output_dir=Path("unused"),
        artifact_names=("artifact.txt",),
        materialization_bridge=_bridge(),
    )

    assert execution is not None


def test_confirmation_publication_execution_rejects_mutated_authority() -> None:
    from src.research.reporting.confirmation_publication_execution import (
        ConfirmationPublicationExecution,
    )

    authority = _authority()

    object.__setattr__(
        authority,
        "authority_identity",
        "sha256:" + "9" * 64,
    )

    with pytest.raises(ValueError):
        ConfirmationPublicationExecution(
            authority=authority,
            output_dir=Path("unused"),
            artifact_names=("artifact.txt",),
            materialization_bridge=_bridge(),
        )


def test_confirmation_publication_execution_rejects_empty_artifacts() -> None:
    from src.research.reporting.confirmation_publication_execution import (
        ConfirmationPublicationExecution,
    )

    with pytest.raises(ValueError):
        ConfirmationPublicationExecution(
            authority=_authority(),
            output_dir=Path("unused"),
            artifact_names=(),
            materialization_bridge=_bridge(),
        )


def test_confirmation_publication_execution_rejects_duplicate_artifacts() -> None:
    from src.research.reporting.confirmation_publication_execution import (
        ConfirmationPublicationExecution,
    )

    with pytest.raises(ValueError):
        ConfirmationPublicationExecution(
            authority=_authority(),
            output_dir=Path("unused"),
            artifact_names=(
                "artifact.txt",
                "artifact.txt",
            ),
            materialization_bridge=_bridge(),
        )
