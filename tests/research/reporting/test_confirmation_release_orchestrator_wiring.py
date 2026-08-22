from __future__ import annotations


def test_confirmation_release_orchestrator_preserves_release_authority_boundary() -> None:
    from src.research.reporting.confirmation_release_authority import (
        ConfirmationReleaseAuthority,
    )

    from src.research.reporting.confirmation_release_orchestrator import (
        ConfirmationReleaseOrchestrator,
    )

    publication_orchestrator = object()

    class Execution:
        def execute(self):
            return "release-result"

    execution = Execution()

    authority = ConfirmationReleaseAuthority(
        publication_chain_identity="sha256:" + "1" * 64,
        release_chain_identity="sha256:" + "2" * 64,
        publication_package_identity="sha256:" + "3" * 64,
    )

    orchestrator = ConfirmationReleaseOrchestrator(
        authority=authority,
        publication_orchestrator=publication_orchestrator,
        execution=execution,
    )

    assert (
        orchestrator.authority.release_chain_identity
        == "sha256:" + "2" * 64
    )

    assert (
        orchestrator.publication_orchestrator
        is publication_orchestrator
    )
