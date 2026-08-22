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


def _package():
    from src.research.reporting.confirmation_release_package import (
        ConfirmationReleasePackage,
    )

    return ConfirmationReleasePackage(
        release_execution_bridge_identity="sha256:" + "4" * 64,
        release_identity="sha256:" + "2" * 64,
        release_attestation_identity="sha256:" + "5" * 64,
        publication_identity="sha256:" + "6" * 64,
        result_identity="sha256:" + "7" * 64,
    )

def test_confirmation_release_orchestrator_executes_release_boundary() -> None:
    from src.research.reporting.confirmation_release_orchestrator import (
        ConfirmationReleaseOrchestrator,
    )

    class Execution:
        def __init__(self) -> None:
            self.called = False
            self.result = _package()

        def execute(self):
            self.called = True
            return self.result

    class Publication:
        def publish(self, *, package):
            return package

    execution = Execution()
    publication = Publication()

    orchestrator = ConfirmationReleaseOrchestrator(
        authority=_authority(),
        publication_orchestrator=publication,
        execution=execution,
    )

    result = orchestrator.release()

    assert execution.called is True
    assert result == execution.result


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
