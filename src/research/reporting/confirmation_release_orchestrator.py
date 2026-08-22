from __future__ import annotations

from src.research.reporting.confirmation_release_authority import (
    ConfirmationReleaseAuthority,
)
from src.research.reporting.confirmation_release_package import (
    ConfirmationReleasePackage,
)
from src.research.reporting.confirmation_release_package_verifier import (
    verify_confirmation_release_package_identity,
)


class ConfirmationReleaseOrchestrator:
    def __init__(
        self,
        *,
        authority: ConfirmationReleaseAuthority,
        publication_orchestrator,
        execution=None,
    ) -> None:
        if not isinstance(
            authority,
            ConfirmationReleaseAuthority,
        ):
            raise ValueError(
                "invalid confirmation release authority"
            )

        if publication_orchestrator is None:
            raise TypeError(
                "publication_orchestrator is required"
            )

        if execution is None:
            raise TypeError(
                "execution is required"
            )

        self.authority = authority
        self.publication_orchestrator = (
            publication_orchestrator
        )
        self.execution = execution


    def release(self):
        result = self.execution.execute()

        if not isinstance(
            result,
            ConfirmationReleasePackage,
        ):
            raise TypeError(
                "execution result must be ConfirmationReleasePackage"
            )

        verify_confirmation_release_package_identity(
            package_identity=result.package_identity,
            release_execution_bridge_identity=(
                result.release_execution_bridge_identity
            ),
            release_identity=result.release_identity,
            release_attestation_identity=(
                result.release_attestation_identity
            ),
            publication_identity=result.publication_identity,
            result_identity=result.result_identity,
        )

        published = self.publication_orchestrator.publish(
            package=result,
        )

        execution_identity = getattr(
            result,
            "result_identity",
            None,
        )

        publication_identity = getattr(
            published,
            "result_identity",
            None,
        )

        if (
            execution_identity is not None
            and publication_identity is not None
            and execution_identity != publication_identity
        ):
            raise ValueError(
                "release orchestrator result identity mismatch"
            )

        execution_artifact_identity = getattr(
            result,
            "artifact_identity",
            None,
        )

        publication_artifact_identity = getattr(
            published,
            "artifact_identity",
            None,
        )

        if (
            execution_artifact_identity is not None
            and publication_artifact_identity is not None
            and execution_artifact_identity
            != publication_artifact_identity
        ):
            raise ValueError(
                "release orchestrator artifact identity mismatch"
            )

        return published
