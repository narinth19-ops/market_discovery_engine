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


def test_confirmation_release_orchestrator_publishes_release_result() -> None:
    from src.research.reporting.confirmation_release_orchestrator import (
        ConfirmationReleaseOrchestrator,
    )

    class Execution:
        def execute(self):
            return "release-result"

    class Publication:
        def __init__(self):
            self.received = None

        def publish(self, value):
            self.received = value
            return "published-result"

    execution = Execution()
    publication = Publication()

    orchestrator = ConfirmationReleaseOrchestrator(
        authority=_authority(),
        execution=execution,
        publication_orchestrator=publication,
    )

    result = orchestrator.release()

    assert publication.received == "release-result"
    assert result == "published-result"


def test_confirmation_release_orchestrator_requires_publication_contract() -> None:
    from src.research.reporting.confirmation_release_orchestrator import (
        ConfirmationReleaseOrchestrator,
    )

    class Execution:
        def execute(self):
            return "release-result"

    with pytest.raises(AttributeError):
        ConfirmationReleaseOrchestrator(
            authority=_authority(),
            execution=Execution(),
            publication_orchestrator=object(),
        ).release()
