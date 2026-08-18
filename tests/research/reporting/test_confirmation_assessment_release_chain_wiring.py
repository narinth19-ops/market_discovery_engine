import importlib


def test_confirmation_assessment_release_chain_wiring_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_chain_wiring"
    )

    assert hasattr(
        module,
        "build_confirmation_assessment_release_chain",
    )


def test_confirmation_assessment_release_chain_wiring_preserves_source_identity() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_chain_wiring"
    )

    first = module.build_confirmation_assessment_release_chain(
        assessment_release_package_identity="sha256:" + "1" * 64,
        execution_release_bridge_identity="sha256:" + "2" * 64,
        release_attestation_identity="sha256:" + "3" * 64,
        publication_identity="sha256:" + "4" * 64,
        result_identity="sha256:" + "5" * 64,
    )

    changed = module.build_confirmation_assessment_release_chain(
        assessment_release_package_identity="sha256:" + "9" * 64,
        execution_release_bridge_identity="sha256:" + "2" * 64,
        release_attestation_identity="sha256:" + "3" * 64,
        publication_identity="sha256:" + "4" * 64,
        result_identity="sha256:" + "5" * 64,
    )

    assert (
        first.chain_identity
        != changed.chain_identity
    )

    assert (
        first.assessment_release_package_identity
        == "sha256:" + "1" * 64
    )

    assert (
        first.execution_release_bridge_identity
        == "sha256:" + "2" * 64
    )

    assert (
        first.release_attestation_identity
        == "sha256:" + "3" * 64
    )

    assert (
        first.publication_identity
        == "sha256:" + "4" * 64
    )

    assert (
        first.result_identity
        == "sha256:" + "5" * 64
    )
