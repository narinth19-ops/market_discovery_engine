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

    package = ConfirmationReleasePackage(
        release_execution_bridge_identity="sha256:" + "4" * 64,
        release_identity="sha256:" + "2" * 64,
        release_attestation_identity="sha256:" + "5" * 64,
        publication_identity="sha256:" + "6" * 64,
        result_identity="sha256:" + "7" * 64,
    )
    object.__setattr__(
        package,
        "artifact_identity",
        "sha256:" + "a" * 64,
    )
    return package

def test_confirmation_release_orchestrator_rejects_artifact_identity_drift():
    from src.research.reporting.confirmation_release_orchestrator import (
        ConfirmationReleaseOrchestrator,
    )

    class Execution:
        def execute(self):
            return _package()

    class Publication:
        def publish(self, *, package):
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
