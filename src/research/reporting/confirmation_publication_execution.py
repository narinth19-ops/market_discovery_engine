from __future__ import annotations

from pathlib import Path
from typing import Sequence

from src.research.reporting.confirmation_execution_package import (
    ConfirmationExecutionPackage,
)

from src.research.reporting.confirmation_publication_authority import (
    ConfirmationPublicationAuthority,
)

from src.research.reporting.confirmation_publication_execution_materialization_bridge import (
    ConfirmationPublicationExecutionMaterializationBridge,
)

from src.research.reporting.confirmation_publication_authority_verifier import (
    verify_confirmation_publication_authority_identity,
)

from src.research.reporting.confirmation_execution_package_verifier import (
    verify_confirmation_execution_package_identity,
)


class ConfirmationPublicationExecution:
    def __init__(
        self,
        *,
        authority: ConfirmationPublicationAuthority,
        output_dir: Path,
        artifact_names: Sequence[str],
        materialization_bridge: ConfirmationPublicationExecutionMaterializationBridge,
    ) -> None:
        if not isinstance(
            authority,
            ConfirmationPublicationAuthority,
        ):
            raise ValueError(
                "invalid confirmation publication authority"
            )

        verify_confirmation_publication_authority_identity(
            authority_identity=authority.authority_identity,
            publication_package_identity=(
                authority.publication_package_identity
            ),
            publication_chain_identity=(
                authority.publication_chain_identity
            ),
            artifact_attestation_identity=(
                authority.artifact_attestation_identity
            ),
        )

        names = tuple(artifact_names)

        if not names:
            raise ValueError(
                "artifact_names must not be empty"
            )

        if len(set(names)) != len(names):
            raise ValueError(
                "artifact_names must be unique"
            )

        self.authority = authority
        self.output_dir = Path(output_dir)
        if not isinstance(
            materialization_bridge,
            ConfirmationPublicationExecutionMaterializationBridge,
        ):
            raise TypeError(
                "materialization_bridge must be ConfirmationPublicationExecutionMaterializationBridge"
            )

        self.artifact_names = names
        self.materialization_bridge = materialization_bridge

    def execute(
        self,
        execution_package: ConfirmationExecutionPackage,
    ) -> tuple[str, ...]:

        if not isinstance(
            execution_package,
            ConfirmationExecutionPackage,
        ):
            raise TypeError(
                "execution_package must be ConfirmationExecutionPackage"
            )

        verify_confirmation_execution_package_identity(
            package_identity=execution_package.package_identity,
            candidate_manifest_identity=(
                execution_package.candidate_manifest_identity
            ),
            execution_contract_identity=(
                execution_package.execution_contract_identity
            ),
            execution_identity=execution_package.execution_identity,
            future_input_identity=(
                execution_package.future_input_identity
            ),
            execution_boundary_identity=(
                execution_package.execution_boundary_identity
            ),
            result_identity=execution_package.result_identity,
        )

        return self.materialization_bridge.execute(
            execution_package,
        )
