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

def test_confirmation_release_orchestrator_publishes_release_result() -> None:
    from src.research.reporting.confirmation_release_orchestrator import (
        ConfirmationReleaseOrchestrator,
    )

    release_result = _package()

    class Execution:
        def execute(self):
            return release_result

    class Publication:
        def __init__(self):
            self.received = None

        def publish(self, *, package):
            self.received = package
            return "published-result"

    execution = Execution()
    publication = Publication()

    orchestrator = ConfirmationReleaseOrchestrator(
        authority=_authority(),
        execution=execution,
        publication_orchestrator=publication,
    )

    result = orchestrator.release()

    assert publication.received == release_result
    assert result == "published-result"


def test_confirmation_release_orchestrator_requires_publication_contract() -> None:
    from src.research.reporting.confirmation_release_orchestrator import (
        ConfirmationReleaseOrchestrator,
    )

    class Execution:
        def execute(self):
            return _package()

    with pytest.raises(AttributeError):
        ConfirmationReleaseOrchestrator(
            authority=_authority(),
            execution=Execution(),
            publication_orchestrator=object(),
        ).release()
