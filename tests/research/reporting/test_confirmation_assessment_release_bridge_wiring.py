import importlib


def test_confirmation_assessment_release_bridge_wiring_contract_exists() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_bridge_wiring"
    )

    assert hasattr(
        module,
        "build_confirmation_assessment_release_bridge",
    )


def test_confirmation_assessment_release_bridge_wiring_preserves_source_identity() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_assessment_release_bridge_wiring"
    )

    first = module.build_confirmation_assessment_release_bridge(
        assessment_release_identity="sha256:" + "1" * 64,
        release_attestation_identity="sha256:" + "2" * 64,
        publication_identity="sha256:" + "3" * 64,
        result_identity="sha256:" + "4" * 64,
    )

    changed = module.build_confirmation_assessment_release_bridge(
        assessment_release_identity="sha256:" + "9" * 64,
        release_attestation_identity="sha256:" + "2" * 64,
        publication_identity="sha256:" + "3" * 64,
        result_identity="sha256:" + "4" * 64,
    )

    assert first.bridge_identity != changed.bridge_identity
