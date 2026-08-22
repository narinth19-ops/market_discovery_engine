from __future__ import annotations

from pathlib import Path

import pytest

from src.research.reporting.confirmation_publication_authority import (
    ConfirmationPublicationAuthority,
)
from src.research.reporting.confirmation_publication_orchestrator import (
    ConfirmationPublicationOrchestrator,
)
from src.research.reporting.confirmation_publication_promotion import (
    ConfirmationPublicationPromotion,
)
from src.research.reporting.confirmation_release_package import (
    ConfirmationReleasePackage,
)
from src.research.reporting.immutable_research_publication import (
    ImmutableResearchPublisher,
)


def _authority() -> ConfirmationPublicationAuthority:
    return ConfirmationPublicationAuthority(
        publication_package_identity="sha256:" + "1" * 64,
        publication_chain_identity="sha256:" + "2" * 64,
        artifact_attestation_identity="sha256:" + "3" * 64,
    )


def _package() -> ConfirmationReleasePackage:
    return ConfirmationReleasePackage(
        release_execution_bridge_identity="sha256:" + "4" * 64,
        release_identity="sha256:" + "5" * 64,
        release_attestation_identity="sha256:" + "6" * 64,
        publication_identity="sha256:" + "7" * 64,
        result_identity="sha256:" + "8" * 64,
    )


class _RecordingPromotion(ConfirmationPublicationPromotion):
    def __init__(self, *, publisher: ImmutableResearchPublisher) -> None:
        super().__init__(publisher=publisher)
        object.__setattr__(self, "received_package", None)

    def promote(
        self,
        *,
        package: ConfirmationReleasePackage,
    ) -> ConfirmationReleasePackage:
        object.__setattr__(self, "received_package", package)
        return package


def _orchestrator(
    tmp_path: Path,
    *,
    authority: ConfirmationPublicationAuthority | None = None,
) -> tuple[ConfirmationPublicationOrchestrator, _RecordingPromotion]:
    promotion = _RecordingPromotion(
        publisher=ImmutableResearchPublisher(
            tmp_path / "published",
        ),
    )
    return (
        ConfirmationPublicationOrchestrator(
            authority=authority or _authority(),
            output_dir=tmp_path / "published",
            promotion=promotion,
        ),
        promotion,
    )


def test_publication_orchestrator_preserves_exact_release_package(
    tmp_path: Path,
) -> None:
    package = _package()
    orchestrator, promotion = _orchestrator(tmp_path)

    result = orchestrator.publish(package=package)

    assert promotion.received_package is package
    assert result is package


def test_publication_orchestrator_rejects_missing_release_package(
    tmp_path: Path,
) -> None:
    orchestrator, promotion = _orchestrator(tmp_path)

    with pytest.raises(TypeError, match="package"):
        orchestrator.publish()

    assert promotion.received_package is None


def test_publication_orchestrator_rejects_mutated_package_identity(
    tmp_path: Path,
) -> None:
    package = _package()
    orchestrator, promotion = _orchestrator(tmp_path)
    object.__setattr__(
        package,
        "package_identity",
        "sha256:" + "9" * 64,
    )

    with pytest.raises(ValueError, match="package identity"):
        orchestrator.publish(package=package)

    assert promotion.received_package is None


@pytest.mark.parametrize(
    "field_name",
    (
        "release_identity",
        "result_identity",
    ),
)
def test_publication_orchestrator_rejects_mutated_release_lineage(
    tmp_path: Path,
    field_name: str,
) -> None:
    package = _package()
    orchestrator, promotion = _orchestrator(tmp_path)
    object.__setattr__(
        package,
        field_name,
        "sha256:" + "9" * 64,
    )

    with pytest.raises(ValueError, match="package identity"):
        orchestrator.publish(package=package)

    assert promotion.received_package is None


def test_publication_orchestrator_keeps_authority_verification_active(
    tmp_path: Path,
) -> None:
    authority = _authority()
    object.__setattr__(
        authority,
        "authority_identity",
        "sha256:" + "9" * 64,
    )

    with pytest.raises(ValueError):
        _orchestrator(
            tmp_path,
            authority=authority,
        )
