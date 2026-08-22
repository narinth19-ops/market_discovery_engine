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


def test_confirmation_release_orchestrator_exists() -> None:
    from src.research.reporting.confirmation_release_orchestrator import (
        ConfirmationReleaseOrchestrator,
    )

    assert ConfirmationReleaseOrchestrator is not None


def test_confirmation_release_orchestrator_requires_authority() -> None:
    from src.research.reporting.confirmation_release_orchestrator import (
        ConfirmationReleaseOrchestrator,
    )

    with pytest.raises(ValueError):
        ConfirmationReleaseOrchestrator(
            authority=None,
            publication_orchestrator=object(),
        )


def test_confirmation_release_orchestrator_requires_publication_orchestrator() -> None:
    from src.research.reporting.confirmation_release_orchestrator import (
        ConfirmationReleaseOrchestrator,
    )

    with pytest.raises(TypeError):
        ConfirmationReleaseOrchestrator(
            authority=_authority(),
            publication_orchestrator=None,
        )


def test_confirmation_release_orchestrator_preserves_dependencies() -> None:
    from src.research.reporting.confirmation_release_orchestrator import (
        ConfirmationReleaseOrchestrator,
    )

    publication_orchestrator = object()
    execution = object()

    orchestrator = ConfirmationReleaseOrchestrator(
        authority=_authority(),
        publication_orchestrator=publication_orchestrator,
        execution=execution,
    )

    assert orchestrator.authority.release_chain_identity == (
        "sha256:" + "2" * 64
    )

    assert orchestrator.publication_orchestrator is (
        publication_orchestrator
    )

    assert orchestrator.execution is execution
