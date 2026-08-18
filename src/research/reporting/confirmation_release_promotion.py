from __future__ import annotations

from dataclasses import dataclass

from src.research.reporting.confirmation_release_execution import (
    ConfirmationReleaseExecution,
)


@dataclass(frozen=True)
class ConfirmationReleasePromotion:
    execution: ConfirmationReleaseExecution

    def __init__(
        self,
        *,
        execution: ConfirmationReleaseExecution,
    ) -> None:
        if not isinstance(
            execution,
            ConfirmationReleaseExecution,
        ):
            raise TypeError(
                "execution must be ConfirmationReleaseExecution"
            )

        object.__setattr__(
            self,
            "execution",
            execution,
        )
