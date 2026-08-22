from __future__ import annotations

import pytest

from src.research.reporting.confirmation_release_authority import (
    ConfirmationReleaseAuthority,
)
from src.research.reporting.confirmation_release_orchestrator import (
    ConfirmationReleaseOrchestrator,
)
from src.research.reporting.confirmation_release_package import (
    ConfirmationReleasePackage,
)


def _package() -> ConfirmationReleasePackage:
    return ConfirmationReleasePackage(
        release_execution_bridge_identity="sha256:" + "1" * 64,
        release_identity="sha256:" + "2" * 64,
        release_attestation_identity="sha256:" + "3" * 64,
        publication_identity="sha256:" + "4" * 64,
        result_identity="sha256:" + "5" * 64,
    )


def _authority() -> ConfirmationReleaseAuthority:
    return ConfirmationReleaseAuthority(
        publication_chain_identity="sha256:" + "6" * 64,
        release_chain_identity="sha256:" + "2" * 64,
        publication_package_identity="sha256:" + "7" * 64,
    )


class _Execution:
    def __init__(self, package: ConfirmationReleasePackage) -> None:
        self.package = package

    def execute(self) -> ConfirmationReleasePackage:
        return self.package


class _Publication:
    def __init__(self) -> None:
        self.received_package = None

    def publish(
        self,
        *,
        package: ConfirmationReleasePackage,
    ) -> ConfirmationReleasePackage:
        self.received_package = package
        return package


def _orchestrator(
    package: ConfirmationReleasePackage,
) -> tuple[ConfirmationReleaseOrchestrator, _Publication]:
    publication = _Publication()
    return (
        ConfirmationReleaseOrchestrator(
            authority=_authority(),
            publication_orchestrator=publication,
            execution=_Execution(package),
        ),
        publication,
    )


def test_release_orchestrator_hands_off_exact_package_by_keyword() -> None:
    package = _package()
    orchestrator, publication = _orchestrator(package)

    result = orchestrator.release()

    assert publication.received_package is package
    assert result is package
    for field_name in (
        "package_identity",
        "release_identity",
        "result_identity",
        "release_execution_bridge_identity",
        "release_attestation_identity",
        "publication_identity",
    ):
        assert getattr(publication.received_package, field_name) == getattr(
            package,
            field_name,
        )


@pytest.mark.parametrize(
    "field_name",
    (
        "package_identity",
        "release_identity",
        "result_identity",
        "release_execution_bridge_identity",
        "release_attestation_identity",
        "publication_identity",
    ),
)
def test_release_orchestrator_rejects_mutated_lineage_before_publication(
    field_name: str,
) -> None:
    package = _package()
    orchestrator, publication = _orchestrator(package)
    object.__setattr__(
        package,
        field_name,
        "sha256:" + "9" * 64,
    )

    with pytest.raises(ValueError, match="package identity"):
        orchestrator.release()

    assert publication.received_package is None
