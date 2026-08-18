import importlib


def test_confirmation_assessment_release_publication_wiring_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_wiring"
    )

    assert hasattr(
        module,
        "build_confirmation_assessment_release_publication",
    )


def test_confirmation_assessment_release_publication_wiring_preserves_source_identity() -> None:
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_identity"
    )
    attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_attestation"
    )
    attestation_verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_attestation_verifier"
    )
    finalization_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_finalization"
    )
    release_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_release"
    )
    publication_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication"
    )
    wiring_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_wiring"
    )

    identity = (
        identity_module.ConfirmationAssessmentReleasePublicationArtifactPublicationIdentity(
            publication_identity="sha256:" + "1" * 64,
        )
    )

    attestation = (
        attestation_module.ConfirmationAssessmentReleasePublicationArtifactPublicationAttestation(
            publication_identity=identity,
        )
    )

    verifier = (
        attestation_verifier_module.ConfirmationAssessmentReleasePublicationArtifactPublicationAttestationVerifier(
            publication_attestation=attestation,
        )
    )

    finalization = (
        finalization_module.ConfirmationAssessmentReleasePublicationArtifactPublicationFinalization(
            publication_attestation_verifier=verifier,
        )
    )

    artifact_release = (
        release_module.ConfirmationAssessmentReleasePublicationArtifactRelease(
            finalization=finalization,
        )
    )

    publication = (
        wiring_module.build_confirmation_assessment_release_publication(
            artifact_release=artifact_release,
        )
    )

    assert (
        publication.artifact_release.finalization
        .publication_attestation_verifier
        .publication_attestation
        .publication_identity
        is identity
    )
