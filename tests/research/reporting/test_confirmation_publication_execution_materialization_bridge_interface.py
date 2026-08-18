from __future__ import annotations


def test_confirmation_publication_execution_materialization_bridge_exposes_execute() -> None:
    from src.research.reporting.confirmation_publication_execution_materialization_bridge import (
        ConfirmationPublicationExecutionMaterializationBridge,
    )

    assert hasattr(
        ConfirmationPublicationExecutionMaterializationBridge,
        "execute",
    )
