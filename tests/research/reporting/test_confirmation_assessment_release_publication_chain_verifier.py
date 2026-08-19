import importlib

import pytest


def test_confirmation_assessment_release_publication_chain_verifier_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_chain_verifier"
    )

    assert hasattr(
        module,
        "verify_confirmation_assessment_release_publication_chain_identity",
    )


def test_confirmation_assessment_release_publication_chain_verifier_accepts_valid_identity() -> None:
    chain_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_chain"
    )

    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_chain_verifier"
    )

    chain = chain_module.ConfirmationAssessmentReleasePublicationChain(
        assessment_release_chain_identity="sha256:" + "1" * 64,
        publication_identity="sha256:" + "2" * 64,
        release_attestation_identity="sha256:" + "3" * 64,
        result_identity="sha256:" + "4" * 64,
    )

    result = (
        verifier_module.verify_confirmation_assessment_release_publication_chain_identity(
            assessment_release_chain_identity=(
                chain.assessment_release_chain_identity
            ),
            publication_identity=(
                chain.publication_identity
            ),
            release_attestation_identity=(
                chain.release_attestation_identity
            ),
            result_identity=(
                chain.result_identity
            ),
            chain_identity=(
                chain.chain_identity
            ),
        )
    )

    assert result == chain.chain_identity


def test_confirmation_assessment_release_publication_chain_verifier_rejects_mutation() -> None:
    chain_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_chain"
    )

    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_chain_verifier"
    )

    chain = chain_module.ConfirmationAssessmentReleasePublicationChain(
        assessment_release_chain_identity="sha256:" + "1" * 64,
        publication_identity="sha256:" + "2" * 64,
        release_attestation_identity="sha256:" + "3" * 64,
        result_identity="sha256:" + "4" * 64,
    )

    mutated_identity = (
        "sha256:" + "9" * 64
    )

    try:
        verifier_module.verify_confirmation_assessment_release_publication_chain_identity(
            assessment_release_chain_identity=(
                chain.assessment_release_chain_identity
            ),
            publication_identity=(
                chain.publication_identity
            ),
            release_attestation_identity=(
                chain.release_attestation_identity
            ),
            result_identity=(
                chain.result_identity
            ),
            chain_identity=mutated_identity,
        )
    except ValueError:
        return

    raise AssertionError(
        "mutation must be rejected"
    )




def test_confirmation_assessment_release_publication_chain_verifier_rejects_invalid_dependency_identity_format() -> None:
    verifier_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_chain_verifier"
    )

    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_chain"
    )

    invalid_dependency = "invalid-chain"

    valid_identity = (
        identity_module.compute_confirmation_assessment_release_publication_chain_identity(
            assessment_release_chain_identity=invalid_dependency,
            publication_identity="sha256:" + "2" * 64,
            release_attestation_identity="sha256:" + "3" * 64,
            result_identity="sha256:" + "4" * 64,
        )
    )

    with pytest.raises(ValueError):
        verifier_module.verify_confirmation_assessment_release_publication_chain_identity(
            assessment_release_chain_identity=invalid_dependency,
            publication_identity="sha256:" + "2" * 64,
            release_attestation_identity="sha256:" + "3" * 64,
            result_identity="sha256:" + "4" * 64,
            chain_identity=valid_identity,
        )
