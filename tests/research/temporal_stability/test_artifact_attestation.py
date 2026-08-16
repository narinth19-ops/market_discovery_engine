from __future__ import annotations

import importlib
import inspect
import re

import pytest


MODULE = (
    "src.research.temporal_stability.artifact_attestation"
)

_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(
            f"artifact attestation boundary is missing: {error}"
        )


def _artifact():
    return {
        "source_id": "S02",
        "artifact_identity": (
            "sha256:"
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
        ),
        "expected_sha256": (
            "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
            "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
        ),
        "authority_type": "source-authority",
        "contract_version": 1,
        "source_schema_version": 1,
        "issuer_identity": (
            "sha256:"
            "cccccccccccccccccccccccccccccccc"
            "cccccccccccccccccccccccccccccccc"
        ),
    }


def test_public_api_exists() -> None:
    module = _module()

    assert hasattr(module, "ArtifactAttestedSource")
    assert hasattr(module, "attest_source_artifact")


def test_signature_is_exact() -> None:
    signature = inspect.signature(
        _module().attest_source_artifact
    )

    assert tuple(signature.parameters) == (
        "source_id",
        "artifact_identity",
        "expected_sha256",
        "authority_type",
        "contract_version",
        "source_schema_version",
        "issuer_identity",
    )


def test_attestation_identity_is_sha256() -> None:
    result = _module().attest_source_artifact(**_artifact())

    assert _IDENTITY.fullmatch(
        result.attestation_identity
    )


def test_attestation_identity_is_deterministic() -> None:
    module = _module()

    assert (
        module.attest_source_artifact(**_artifact())
        ==
        module.attest_source_artifact(**_artifact())
    )


def test_changed_digest_changes_identity() -> None:
    module = _module()

    first = module.attest_source_artifact(
        **_artifact()
    )

    changed = _artifact()
    changed["expected_sha256"] = "d" * 64

    second = module.attest_source_artifact(
        **changed
    )

    assert (
        first.attestation_identity
        !=
        second.attestation_identity
    )


def test_rejects_invalid_artifact_identity() -> None:
    with pytest.raises((TypeError, ValueError)):
        _module().attest_source_artifact(
            **{
                **_artifact(),
                "artifact_identity": "invalid",
            }
        )


def test_rejects_invalid_issuer_identity() -> None:
    with pytest.raises((TypeError, ValueError)):
        _module().attest_source_artifact(
            **{
                **_artifact(),
                "issuer_identity": "invalid",
            }
        )
