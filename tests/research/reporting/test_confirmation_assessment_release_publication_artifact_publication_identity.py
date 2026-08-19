import importlib

import pytest


def test_confirmation_assessment_release_publication_artifact_publication_identity_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_identity"
    )

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationArtifactPublicationIdentity",
    )


def test_confirmation_assessment_release_publication_artifact_publication_identity_preserves_publication() -> None:
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_identity"
    )
    attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_attestation"
    )
    attestation_verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_attestation_verifier"
    )
    package_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_package"
    )
    package_verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_package_verifier"
    )
    publication_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication"
    )
    publication_verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_verifier"
    )
    wiring_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_wiring"
    )
    publication_identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_identity"
    )

    artifact_identity = (
        identity_module.ConfirmationAssessmentReleasePublicationArtifactIdentity(
            artifact_bridge_identity="sha256:" + "9" * 64,
        )
    )

    attestation = (
        attestation_module.ConfirmationAssessmentReleasePublicationArtifactAttestation(
            artifact_identity=artifact_identity,
        )
    )

    attestation_verifier = (
        attestation_verifier_module.ConfirmationAssessmentReleasePublicationArtifactAttestationVerifier(
            attestation=attestation,
        )
    )

    package = (
        package_module.ConfirmationAssessmentReleasePublicationArtifactPackage(
            artifact_attestation=attestation_verifier,
        )
    )

    package_verifier = (
        package_verifier_module.ConfirmationAssessmentReleasePublicationArtifactPackageVerifier(
            package=package,
        )
    )

    publication = (
        publication_module.ConfirmationAssessmentReleasePublicationArtifactPublication(
            package_verifier=package_verifier,
        )
    )

    publication_verifier = (
        publication_verifier_module.ConfirmationAssessmentReleasePublicationArtifactPublicationVerifier(
            publication=publication,
        )
    )

    wired = (
        wiring_module.build_confirmation_assessment_release_publication_artifact_publication(
            publication=publication_verifier,
        )
    )

    publication_identity = (
        publication_identity_module.ConfirmationAssessmentReleasePublicationArtifactPublicationIdentity(
            publication=wired,
        )
    )

    assert (
        publication_identity.publication.publication.package_verifier.package
        .artifact_attestation.attestation.artifact_identity.artifact_identity
        == artifact_identity.artifact_identity
    )


def test_confirmation_assessment_release_publication_artifact_publication_identity_changes_on_publication_mutation() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_identity"
    )

    first = module.ConfirmationAssessmentReleasePublicationArtifactPublicationIdentity(
        publication_identity="sha256:" + "1" * 64,
    )

    changed = module.ConfirmationAssessmentReleasePublicationArtifactPublicationIdentity(
        publication_identity="sha256:" + "2" * 64,
    )

    assert first.publication_identity != changed.publication_identity


def test_confirmation_assessment_release_publication_artifact_publication_identity_rejects_invalid_publication() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_identity"
    )

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationArtifactPublicationIdentity(
            publication="invalid",
        )


def test_confirmation_assessment_release_publication_artifact_publication_identity_rejects_invalid_publication_identity_format() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_identity"
    )

    with pytest.raises(ValueError):
        module.ConfirmationAssessmentReleasePublicationArtifactPublicationIdentity(
            publication_identity="invalid-publication",
        )


def test_confirmation_assessment_release_publication_artifact_publication_identity_is_independent_of_object_repr() -> None:
    import importlib

    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_identity"
    )

    identity_a = module.ConfirmationAssessmentReleasePublicationArtifactPublicationIdentity(
        publication_identity="sha256:" + "a" * 64,
    )

    identity_b = module.ConfirmationAssessmentReleasePublicationArtifactPublicationIdentity(
        publication_identity="sha256:" + "a" * 64,
    )

    assert (
        identity_a.publication_identity
        ==
        identity_b.publication_identity
    )


def test_confirmation_assessment_release_publication_artifact_publication_identity_uses_artifact_identity_chain() -> None:
    import importlib

    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_identity"
    )

    publication_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication"
    )

    class FakePublication:
        def __str__(self) -> str:
            return "unstable-object-representation"

        package_verifier = type(
            "Verifier",
            (),
            {
                "package": type(
                    "Package",
                    (),
                    {
                        "artifact_attestation": type(
                            "AttestationVerifier",
                            (),
                            {
                                "attestation": type(
                                    "Attestation",
                                    (),
                                    {
                                        "artifact_identity": type(
                                            "ArtifactIdentity",
                                            (),
                                            {
                                                "artifact_identity": (
                                                    "sha256:"
                                                    + "b" * 64
                                                )
                                            },
                                        )()
                                    },
                                )()
                            },
                        )()
                    },
                )()
            },
        )()

    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_artifact_publication_verifier"
    )

    verifier = object.__new__(
        verifier_module.ConfirmationAssessmentReleasePublicationArtifactPublicationVerifier
    )

    object.__setattr__(
        verifier,
        "publication",
        FakePublication(),
    )

    first = (
        module.ConfirmationAssessmentReleasePublicationArtifactPublicationIdentity(
            publication=verifier
        )
    )

    expected = (
        module.compute_confirmation_assessment_release_publication_artifact_publication_identity(
            publication_identity=(
                "sha256:"
                + "b" * 64
            )
        )
    )

    assert first.publication_identity == expected
