from __future__ import annotations

from src.research.analysis.confirmation_assessment_aggregate import (
    ConfirmationAssessmentAggregate,
    compute_confirmation_assessment_aggregate_identity,
    verify_confirmation_assessment_aggregate,
)

from src.research.analysis.confirmation_assessment_release import (
    ConfirmationAssessmentRelease,
    compute_confirmation_assessment_release_identity,
    verify_confirmation_assessment_release,
)


def test_confirmation_assessment_release_chain_topology() -> None:
    confirmation_result_identity = (
        "sha256:" + "1" * 64
    )

    assessment_identity = (
        "sha256:" + "2" * 64
    )

    assessment_registry_identity = (
        "sha256:" + "3" * 64
    )

    assessment_attestation_identity = (
        "sha256:" + "4" * 64
    )

    assessment_publication_identity = (
        "sha256:" + "5" * 64
    )

    aggregate_identity = (
        compute_confirmation_assessment_aggregate_identity(
            confirmation_result_identity=(
                confirmation_result_identity
            ),
            assessment_identity=assessment_identity,
            assessment_registry_identity=(
                assessment_registry_identity
            ),
            assessment_attestation_identity=(
                assessment_attestation_identity
            ),
            assessment_publication_identity=(
                assessment_publication_identity
            ),
        )
    )

    aggregate = ConfirmationAssessmentAggregate(
        aggregate_identity=aggregate_identity,
        confirmation_result_identity=(
            confirmation_result_identity
        ),
        assessment_identity=assessment_identity,
        assessment_registry_identity=(
            assessment_registry_identity
        ),
        assessment_attestation_identity=(
            assessment_attestation_identity
        ),
        assessment_publication_identity=(
            assessment_publication_identity
        ),
    )

    verify_confirmation_assessment_aggregate(
        aggregate
    )

    aggregate_attestation_identity = (
        "sha256:" + "6" * 64
    )

    publication_identity = (
        "sha256:" + "7" * 64
    )

    release_identity = (
        compute_confirmation_assessment_release_identity(
            aggregate_identity=aggregate_identity,
            aggregate_attestation_identity=(
                aggregate_attestation_identity
            ),
            publication_identity=publication_identity,
        )
    )

    release = ConfirmationAssessmentRelease(
        release_identity=release_identity,
        aggregate_identity=aggregate_identity,
        aggregate_attestation_identity=(
            aggregate_attestation_identity
        ),
        publication_identity=publication_identity,
    )

    verify_confirmation_assessment_release(
        release
    )

    assert release.release_identity == release_identity
