from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ConfirmationExecutionRunner:
    execution_runtime: object
    publication_execution: object
    release_execution: object

    def __init__(
        self,
        *,
        execution_runtime: object,
        publication_execution: object,
        release_execution: object,
    ) -> None:
        if execution_runtime is None:
            raise TypeError(
                "execution_runtime is required"
            )

        if publication_execution is None:
            raise TypeError(
                "publication_execution is required"
            )

        if release_execution is None:
            raise TypeError(
                "release_execution is required"
            )

        object.__setattr__(
            self,
            "execution_runtime",
            execution_runtime,
        )

        object.__setattr__(
            self,
            "publication_execution",
            publication_execution,
        )

        object.__setattr__(
            self,
            "release_execution",
            release_execution,
        )

    def run(self):
        execution_result = (
            self.execution_runtime.run()
        )

        publication_result = (
            self.publication_execution.execute(
                execution_result,
            )
        )

        return self.release_execution.execute(
            publication_result,
        )
