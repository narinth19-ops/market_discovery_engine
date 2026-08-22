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
            return publish(result)

        return publish()
