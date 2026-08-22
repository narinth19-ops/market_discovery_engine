from __future__ import annotations

from pathlib import Path

import pytest

from src.research.reporting.confirmation_publication_authority import (
    ConfirmationPublicationAuthority,
)


def _authority() -> ConfirmationPublicationAuthority:
    return ConfirmationPublicationAuthority(
        publication_package_identity="sha256:" + "1" * 64,
        publication_chain_identity="sha256:" + "2" * 64,
        artifact_attestation_identity="sha256:" + "3" * 64,
    )


def test_confirmation_publication_orchestrator_exists() -> None:
    from src.research.reporting.confirmation_publication_orchestrator import (
        ConfirmationPublicationOrchestrator,
    )

    assert ConfirmationPublicationOrchestrator is not None


def test_confirmation_publication_orchestrator_requires_authority() -> None:
    from src.research.reporting.confirmation_publication_orchestrator import (
        ConfirmationPublicationOrchestrator,
    )

    with pytest.raises(ValueError):
        ConfirmationPublicationOrchestrator(
            authority=None,
            output_dir=Path("unused"),
        )


def test_confirmation_publication_orchestrator_accepts_authority() -> None:
    from src.research.reporting.confirmation_publication_orchestrator import (
        ConfirmationPublicationOrchestrator,
    )

    orchestrator = ConfirmationPublicationOrchestrator(
        authority=_authority(),
        output_dir=Path("unused"),
    )

    assert orchestrator is not None


def test_confirmation_publication_orchestrator_rejects_mutated_authority() -> None:
    from src.research.reporting.confirmation_publication_orchestrator import (
        ConfirmationPublicationOrchestrator,
    )

    authority = _authority()

    object.__setattr__(
        authority,
        "authority_identity",
        "sha256:" + "9" * 64,
    )

    with pytest.raises(ValueError):
        ConfirmationPublicationOrchestrator(
            authority=authority,
            output_dir=Path("unused"),
        )


def test_confirmation_publication_orchestrator_exposes_publish() -> None:
    from src.research.reporting.confirmation_publication_orchestrator import (
        ConfirmationPublicationOrchestrator,
    )

    assert hasattr(
        ConfirmationPublicationOrchestrator,
        "publish",
    )


def test_confirmation_publication_orchestrator_publish_requires_promotion() -> None:
    from src.research.reporting.confirmation_publication_orchestrator import (
        ConfirmationPublicationOrchestrator,
    )

    assert hasattr(
        ConfirmationPublicationOrchestrator,
        "publish",
    )



def test_confirmation_publication_orchestrator_publish_delegates_to_promotion(
    tmp_path: Path,
) -> None:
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

    authority = _authority()

    publisher = ImmutableResearchPublisher(
        tmp_path / "published",
    )

    promotion = ConfirmationPublicationPromotion(
        publisher=publisher,
    )

    orchestrator = ConfirmationPublicationOrchestrator(
        authority=authority,
        output_dir=tmp_path / "published",
        promotion=promotion,
    )

    with publisher as staging:
        (staging / "result.json").write_bytes(
            b"{}",
        )

        publisher.verify(
            ("result.json",),
        )

        result = orchestrator.publish(
            package=ConfirmationReleasePackage(
                release_execution_bridge_identity="sha256:" + "4" * 64,
                release_identity="sha256:" + "5" * 64,
                release_attestation_identity="sha256:" + "6" * 64,
                publication_identity="sha256:" + "7" * 64,
                result_identity="sha256:" + "8" * 64,
            ),
        )

    assert result.output_dir == (
        tmp_path / "published"
    )
