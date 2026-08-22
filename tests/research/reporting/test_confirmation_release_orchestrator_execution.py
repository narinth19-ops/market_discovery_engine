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


def test_confirmation_release_orchestrator_executes_release_boundary() -> None:
    from src.research.reporting.confirmation_release_orchestrator import (
        ConfirmationReleaseOrchestrator,
    )

    class Execution:
        def __init__(self) -> None:
            self.called = False

        def execute(self):
            self.called = True
            return "release-result"

    class Publication:
        def publish(self, value):
            return value

    execution = Execution()
    publication = Publication()

    orchestrator = ConfirmationReleaseOrchestrator(
        authority=_authority(),
        publication_orchestrator=publication,
        execution=execution,
    )

    result = orchestrator.release()

    assert execution.called is True
    assert result == "release-result"


def test_confirmation_release_orchestrator_requires_execution_boundary() -> None:
    from src.research.reporting.confirmation_release_orchestrator import (
        ConfirmationReleaseOrchestrator,
    )

    with pytest.raises(AttributeError):
        ConfirmationReleaseOrchestrator(
            authority=_authority(),
            publication_orchestrator=object(),
            execution=object(),
        ).release()
