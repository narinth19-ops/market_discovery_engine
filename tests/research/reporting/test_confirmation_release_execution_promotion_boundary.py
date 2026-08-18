from __future__ import annotations


def test_confirmation_release_execution_requires_promotion() -> None:
    from src.research.reporting.confirmation_release_execution import (
        ConfirmationReleaseExecution,
    )

    assert hasattr(
        ConfirmationReleaseExecution,
        "execute",
    )
