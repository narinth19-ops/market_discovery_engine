from __future__ import annotations

from src.research.reporting.confirmation_release_authority import (
    ConfirmationReleaseAuthority,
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

        import inspect

        publish = self.publication_orchestrator.publish
        parameters = inspect.signature(
            publish
        ).parameters

        if parameters:
            published = publish(result)
        else:
            published = publish()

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

        return published
