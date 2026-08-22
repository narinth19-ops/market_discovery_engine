from __future__ import annotations

from dataclasses import dataclass

from src.research.reporting.confirmation_release_package import (
    compute_confirmation_release_package_identity,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePackage:
    package_identity: str
    assessment_release_bridge_identity: str
    release_execution_bridge_identity: str
    release_attestation_identity: str
    publication_identity: str
    result_identity: str


def build_confirmation_assessment_release_package(
    *,
    assessment_release_bridge_identity: str,
    release_execution_bridge_identity: str,
    release_attestation_identity: str,
    publication_identity: str,
    result_identity: str,
) -> ConfirmationAssessmentReleasePackage:
    package_identity = (
        compute_confirmation_release_package_identity(
            release_execution_bridge_identity=(
                release_execution_bridge_identity
            ),
            release_identity=assessment_release_bridge_identity,
            release_attestation_identity=(
                release_attestation_identity
            ),
            publication_identity=publication_identity,
            result_identity=result_identity,
        )
    )

    return ConfirmationAssessmentReleasePackage(
        package_identity=package_identity,
        assessment_release_bridge_identity=(
            assessment_release_bridge_identity
        ),
        release_execution_bridge_identity=(
            release_execution_bridge_identity
        ),
        release_attestation_identity=(
            release_attestation_identity
        ),
        publication_identity=publication_identity,
        result_identity=result_identity,
    )
