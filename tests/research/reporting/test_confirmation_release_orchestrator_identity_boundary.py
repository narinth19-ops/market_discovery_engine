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


def _package(*, result_identity: str):
    from src.research.reporting.confirmation_release_package import (
        ConfirmationReleasePackage,
    )

    return ConfirmationReleasePackage(
        release_execution_bridge_identity="sha256:" + "4" * 64,
        release_identity="sha256:" + "2" * 64,
        release_attestation_identity="sha256:" + "5" * 64,
        publication_identity="sha256:" + "6" * 64,
        result_identity=result_identity,
    )

def test_confirmation_release_orchestrator_preserves_result_identity_boundary():
    from src.research.reporting.confirmation_release_orchestrator import (
        ConfirmationReleaseOrchestrator,
    )

    class Execution:
        def execute(self):
            return _package(
                result_identity="sha256:" + "a" * 64,
            )

    class Publication:
        def publish(self, *, package):
            return type(
                "PublicationResult",
                (),
                {
                    "result_identity": package.result_identity,
                },
            )()

    orchestrator = ConfirmationReleaseOrchestrator(
        authority=_authority(),
        execution=Execution(),
        publication_orchestrator=Publication(),
    )

    result = orchestrator.release()

    assert result.result_identity == "sha256:" + "a" * 64


def test_confirmation_release_orchestrator_rejects_publication_identity_drift():
    from src.research.reporting.confirmation_release_orchestrator import (
        ConfirmationReleaseOrchestrator,
    )

    class Execution:
        def execute(self):
            return _package(
                result_identity="sha256:" + "a" * 64,
            )

    class Publication:
        def publish(self, *, package):
            return type(
                "PublicationResult",
                (),
                {
                    "result_identity": "sha256:" + "b" * 64,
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
        assert "identity" in str(exc)
    else:
        raise AssertionError(
            "expected identity drift rejection"
        )
