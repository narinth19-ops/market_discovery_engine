import importlib


def test_confirmation_assessment_release_publication_chain_wiring_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_chain_wiring"
    )

    assert hasattr(
        module,
        "build_confirmation_assessment_release_publication_chain",
    )


def test_confirmation_assessment_release_publication_chain_wiring_preserves_source_identity() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_chain_wiring"
    )

    first = module.build_confirmation_assessment_release_publication_chain(
        assessment_release_chain_identity="sha256:" + "1" * 64,
        publication_identity="sha256:" + "2" * 64,
        release_attestation_identity="sha256:" + "3" * 64,
        result_identity="sha256:" + "4" * 64,
    )

    changed = module.build_confirmation_assessment_release_publication_chain(
        assessment_release_chain_identity="sha256:" + "9" * 64,
        publication_identity="sha256:" + "2" * 64,
        release_attestation_identity="sha256:" + "3" * 64,
        result_identity="sha256:" + "4" * 64,
    )

    assert first.chain_identity != changed.chain_identity


def test_confirmation_assessment_release_publication_chain_wiring_binds_inputs() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_publication_chain_wiring"
    )

    chain = module.build_confirmation_assessment_release_publication_chain(
        assessment_release_chain_identity="sha256:" + "1" * 64,
        publication_identity="sha256:" + "2" * 64,
        release_attestation_identity="sha256:" + "3" * 64,
        result_identity="sha256:" + "4" * 64,
    )

    assert chain.assessment_release_chain_identity == "sha256:" + "1" * 64
    assert chain.publication_identity == "sha256:" + "2" * 64
    assert chain.release_attestation_identity == "sha256:" + "3" * 64
    assert chain.result_identity == "sha256:" + "4" * 64
    assert chain.chain_identity.startswith("sha256:")
