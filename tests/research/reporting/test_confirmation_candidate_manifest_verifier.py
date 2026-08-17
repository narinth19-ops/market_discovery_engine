import importlib


MODULE = (
    "src.research.reporting.confirmation_candidate_manifest_verifier"
)


def test_confirmation_candidate_manifest_verifier_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "verify_confirmation_candidate_manifest",
    )


def test_confirmation_candidate_manifest_verifier_accepts_valid_identity() -> None:
    verifier = importlib.import_module(MODULE)
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_candidate_manifest"
    )

    manifest_identity = (
        identity_module.ConfirmationCandidateManifest(
            candidates=(
                "sha256:" + "1" * 64,
            ),
        ).manifest_identity
    )

    verifier.verify_confirmation_candidate_manifest(
        manifest_identity=manifest_identity,
        candidate_identities=(
            "sha256:" + "1" * 64,
        ),
    )


def test_confirmation_candidate_manifest_verifier_rejects_identity_mutation() -> None:
    verifier = importlib.import_module(MODULE)

    try:
        verifier.verify_confirmation_candidate_manifest(
            manifest_identity="sha256:" + "9" * 64,
            candidate_identities=(
                "sha256:" + "1" * 64,
            ),
        )
    except ValueError:
        return

    raise AssertionError(
        "mutation must be rejected"
    )
