from __future__ import annotations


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

def test_confirmation_release_orchestrator_wires_publication_orchestrator():
    from src.research.reporting.confirmation_release_orchestrator import (
        ConfirmationReleaseOrchestrator,
    )

    class Execution:
        def execute(self):
            return _package()

    class Publication:
        def __init__(self):
            self.called = False

        def publish(self, *, package):
            self.called = True
            return "published-result"

    execution = Execution()
    publication = Publication()

    orchestrator = ConfirmationReleaseOrchestrator(
        authority=_authority(),
        execution=execution,
        publication_orchestrator=publication,
    )

    result = orchestrator.release()

    assert publication.called is True
    assert result == "published-result"
