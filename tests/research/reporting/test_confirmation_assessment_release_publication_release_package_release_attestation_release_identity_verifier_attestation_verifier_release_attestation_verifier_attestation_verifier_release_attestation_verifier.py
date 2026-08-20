import importlib
import pytest


MODULE = (
    "src.research.reporting."
    "confirmation_assessment_release_publication_release_package_release_attestation_"
    "release_identity_verifier_attestation_verifier_release_attestation_verifier_"
    "attestation_verifier_release_attestation_verifier"
)


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation_verifier_contract_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierReleaseAttestationVerifier",
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation_verifier_preserves_dependency() -> None:
    dependency_module = importlib.import_module(
        "src.research.reporting."
        "confirmation_assessment_release_publication_release_package_release_attestation_"
        "release_identity_verifier_attestation_verifier_release_attestation_verifier_"
        "attestation_verifier_release_attestation_verifier"
    )

    module = importlib.import_module(MODULE)

    dependency = (
        dependency_module
        .ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierReleaseAttestation
        .__new__(
            dependency_module
            .ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierReleaseAttestation
        )
    )

    verifier = (
        module
        .ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierReleaseAttestationVerifier(
            release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation=dependency
        )
    )

    assert (
        verifier.release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation
        is dependency
    )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation_verifier_rejects_invalid_dependency() -> None:
    module = importlib.import_module(MODULE)

    with pytest.raises(TypeError):
        module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierReleaseAttestationVerifier(
            release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation=object()
        )


def test_confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation_verifier_rejects_forged_nested_identity() -> None:
    def forged_carrier(module_name, class_name, field_name, value):
        carrier_class = getattr(importlib.import_module(module_name), class_name)
        carrier = carrier_class.__new__(carrier_class)
        object.__setattr__(carrier, field_name, value)
        return carrier

    prefix = "src.research.reporting."
    module_prefix = (
        "confirmation_assessment_release_publication_release_package_release_"
        "attestation_release_identity_verifier_attestation_verifier"
    )
    class_prefix = (
        "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestation"
        "ReleaseIdentityVerifierAttestationVerifier"
    )

    identity_module_name = (
        prefix
        + "confirmation_assessment_release_publication_release_package_release_"
        "attestation_release_identity"
    )
    identity_class_name = (
        "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestation"
        "ReleaseIdentity"
    )
    identity_class = getattr(
        importlib.import_module(identity_module_name),
        identity_class_name,
    )
    nested = identity_class.__new__(identity_class)
    object.__setattr__(
        nested,
        "release_package_release_attestation_release_identity",
        "sha256:" + "G" * 64,
    )

    wrappers = (
        (
            "confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier",
            "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifier",
            "release_package_release_attestation_release_identity",
        ),
        (
            "confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation",
            "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestation",
            "release_package_release_attestation_release_identity_verifier",
        ),
        (
            "confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier_attestation_verifier",
            "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifier",
            "release_package_release_attestation_release_identity_verifier_attestation",
        ),
        (
            module_prefix + "_release",
            class_prefix + "Release",
            "release_package_release_attestation_release_identity_verifier_attestation_verifier",
        ),
        (
            module_prefix + "_release_attestation",
            class_prefix + "ReleaseAttestation",
            "release_package_release_attestation_release_identity_verifier_attestation_verifier_release",
        ),
        (
            module_prefix + "_release_attestation_verifier",
            class_prefix + "ReleaseAttestationVerifier",
            "release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation",
        ),
        (
            module_prefix + "_release_attestation_verifier_attestation",
            class_prefix + "ReleaseAttestationVerifierAttestation",
            "release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier",
        ),
        (
            module_prefix + "_release_attestation_verifier_attestation_verifier",
            class_prefix + "ReleaseAttestationVerifierAttestationVerifier",
            "release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation",
        ),
        (
            module_prefix + "_release_attestation_verifier_attestation_verifier_release",
            class_prefix + "ReleaseAttestationVerifierAttestationVerifierRelease",
            "release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier",
        ),
        (
            module_prefix
            + "_release_attestation_verifier_attestation_verifier_release_attestation",
            class_prefix + "ReleaseAttestationVerifierAttestationVerifierReleaseAttestation",
            "release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release",
        ),
    )
    for module_name, class_name, field_name in wrappers:
        nested = forged_carrier(
            prefix + module_name,
            class_name,
            field_name,
            nested,
        )

    module = importlib.import_module(MODULE)
    with pytest.raises(ValueError):
        module.ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestationVerifierReleaseAttestationVerifierAttestationVerifierReleaseAttestationVerifier(
            release_package_release_attestation_release_identity_verifier_attestation_verifier_release_attestation_verifier_attestation_verifier_release_attestation=nested,
        )
