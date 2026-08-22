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


def test_confirmation_release_orchestrator_rejects_artifact_identity_drift():
    from src.research.reporting.confirmation_release_orchestrator import (
        ConfirmationReleaseOrchestrator,
    )

    class Execution:
        def execute(self):
            return type(
                "ExecutionResult",
                (),
                {
                    "artifact_identity": "sha256:" + "a" * 64,
                },
            )()

    class Publication:
        def publish(self, result):
            return type(
                "PublicationResult",
                (),
                {
                    "artifact_identity": "sha256:" + "b" * 64,
                },
            )()

    orchestrator = ConfirmationReleaseOrchestrator(
        authority=_authority(),
        execution=Execution(),
        publication_orchestrator=Publication(),
    )

    try:
        orchestrator.release()
    except ValueError as exc:
        assert "artifact" in str(exc)
    else:
        raise AssertionError(
            "expected artifact identity drift rejection"
        )
