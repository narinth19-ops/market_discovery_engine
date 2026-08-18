from __future__ import annotations


def test_confirmation_publication_execution_exposes_execute() -> None:
    from src.research.reporting.confirmation_publication_execution import (
        ConfirmationPublicationExecution,
    )

    assert hasattr(
        ConfirmationPublicationExecution,
        "execute",
    )
