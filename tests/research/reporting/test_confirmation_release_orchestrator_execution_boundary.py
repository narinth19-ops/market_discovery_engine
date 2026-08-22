from __future__ import annotations

import pytest


def _authority():
    from src.research.reporting.confirmation_release_authority import (
        ConfirmationReleaseAuthority,
    )

    return ConfirmationReleaseAuthority(
        publication_chain_identity="sha256:" + "1" * 64,
        release_chain_identity="sha256:" + "2" * 64,
        publication_package_identity="sha256:" + "3" * 64,
    )


def test_confirmation_release_orchestrator_requires_execution() -> None:
    from src.research.reporting.confirmation_release_orchestrator import (
        ConfirmationReleaseOrchestrator,
    )

    with pytest.raises(TypeError):
        ConfirmationReleaseOrchestrator(
            authority=_authority(),
            publication_orchestrator=object(),
            execution=None,
        )


def test_confirmation_release_orchestrator_preserves_execution_boundary() -> None:
    from src.research.reporting.confirmation_release_orchestrator import (
        ConfirmationReleaseOrchestrator,
    )

    execution = object()

    orchestrator = ConfirmationReleaseOrchestrator(
        authority=_authority(),
        publication_orchestrator=object(),
        execution=execution,
    )

    assert orchestrator.execution is execution
