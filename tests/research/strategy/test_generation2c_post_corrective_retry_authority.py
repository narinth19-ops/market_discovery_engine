from __future__ import annotations

from dataclasses import fields
from hashlib import sha256
import json
from pathlib import Path
import shutil

import pytest

from src.research.strategy import (
    generation2c_post_corrective_retry_authority as retry,
)


MANIFEST_PATH = Path(
    "docs/strategy-research/generation-2c/"
    "21-post-corrective-retry-authority-manifest.json"
)
CLAIM_PATH = Path(
    "results/strategy_research/generation_2c/"
    "portfolio_feasibility_execution_claim.json"
)
RESULT_PATH = Path(
    "results/strategy_research/generation_2c/"
    "portfolio_feasibility_result.json"
)
CLAIM_SHA256 = (
    "872cba67ac604587e295883a76d26fc8"
    "6c4fcf5cf73bd5777078ef884b2c68a2"
)
CORRECTIVE_AUTHORITY_IDENTITY = (
    "sha256:53da07d8663d6e05a62e442e4e5388b4"
    "c349ff9883e4b3e922eceb9ff1e75b98"
)
EVALUATOR_SHA256 = (
    "4660d35099ce72904ecda94240bc69ec"
    "e70d72a8bec39d0cdd1f04c582aad3a7"
)


def _copy_verification_state(root: Path) -> None:
    authority = retry.load_generation2c_post_corrective_retry_authority()
    paths = (
        authority.predecessor_execution_claim_path,
        authority.corrective_contract_path,
        authority.retry_authority_contract_path,
        authority.evaluator_path,
        authority.external_source_authority_manifest_path,
        authority.execution_control_authority_manifest_path,
        authority.production_invocation_path,
        authority.retry_authority_verifier_path,
    )

    for path in paths:
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)


def _canonical_identity(document: dict[str, object]) -> str:
    preimage = {
        key: value
        for key, value in document.items()
        if key != "authority_identity"
    }
    canonical = json.dumps(
        preimage,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    return "sha256:" + sha256(canonical).hexdigest()


def test_retry_authority_surface_and_exact_schema() -> None:
    authority = retry.load_generation2c_post_corrective_retry_authority()

    assert retry.GENERATION2C_POST_CORRECTIVE_RETRY_AUTHORITY_PATH == (
        MANIFEST_PATH
    )
    assert tuple(field.name for field in fields(type(authority))) == (
        "contract_version",
        "authority_namespace",
        "attempt_number",
        "authorization_disposition",
        "predecessor_attempt_disposition",
        "predecessor_execution_claim_path",
        "predecessor_execution_claim_sha256",
        "predecessor_claim_reuse_prohibited",
        "corrective_contract_path",
        "corrective_contract_sha256",
        "corrective_authority_identity",
        "retry_authority_contract_path",
        "retry_authority_contract_sha256",
        "evaluator_path",
        "evaluator_sha256",
        "external_source_authority_manifest_path",
        "external_source_authority_identity",
        "execution_control_authority_manifest_path",
        "execution_control_authority_identity",
        "production_invocation_path",
        "production_invocation_sha256",
        "retry_authority_verifier_path",
        "retry_authority_verifier_sha256",
        "generation2b_sizing_replay_authority_identity",
        "generation2b_semantic_identity",
        "generation2b_artifact_identity",
        "target_risk_fraction",
        "strategy_hypothesis_ids",
        "production_destination",
        "authority_identity",
    )


def test_retry_authority_binds_exact_corrective_and_historical_state() -> None:
    authority = retry.load_generation2c_post_corrective_retry_authority()

    assert authority.attempt_number == 2
    assert authority.authorization_disposition == (
        "AUTHORIZED_FOR_POST_CORRECTIVE_RETRY"
    )
    assert authority.predecessor_attempt_disposition == (
        "TERMINATED_PERFORMANCE_DEFECT"
    )
    assert authority.predecessor_execution_claim_path == CLAIM_PATH
    assert authority.predecessor_execution_claim_sha256 == CLAIM_SHA256
    assert authority.predecessor_claim_reuse_prohibited is True
    assert authority.corrective_authority_identity == (
        CORRECTIVE_AUTHORITY_IDENTITY
    )
    assert authority.external_source_authority_identity == (
        CORRECTIVE_AUTHORITY_IDENTITY
    )
    assert authority.evaluator_sha256 == EVALUATOR_SHA256


def test_manifest_identity_is_exact_canonical_content_address() -> None:
    document = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    assert document["authority_identity"] == _canonical_identity(document)
    assert (
        retry.compute_generation2c_post_corrective_retry_authority_identity(
            document
        )
        == document["authority_identity"]
    )


def test_exact_authorized_repository_state_verifies_without_mutation(
    tmp_path: Path,
) -> None:
    authority = retry.load_generation2c_post_corrective_retry_authority()
    _copy_verification_state(tmp_path)
    claim_before = (tmp_path / CLAIM_PATH).read_bytes()

    retry.verify_generation2c_post_corrective_retry_authority(
        authority=authority,
        repository_root=tmp_path,
    )

    assert (tmp_path / CLAIM_PATH).read_bytes() == claim_before
    assert sha256(claim_before).hexdigest() == CLAIM_SHA256
    assert not (tmp_path / RESULT_PATH).exists()


@pytest.mark.parametrize(
    ("field_name", "wrong_value"),
    (
        ("contract_version", 2),
        ("attempt_number", 1),
        ("authorization_disposition", "UNAUTHORIZED"),
        ("predecessor_attempt_disposition", "COMPLETED"),
        ("predecessor_execution_claim_sha256", "0" * 64),
        ("predecessor_claim_reuse_prohibited", False),
        ("corrective_contract_sha256", "7" * 64),
        ("retry_authority_contract_sha256", "c" * 64),
        ("corrective_authority_identity", "sha256:" + "1" * 64),
        ("evaluator_sha256", "2" * 64),
        ("external_source_authority_identity", "sha256:" + "3" * 64),
        ("execution_control_authority_identity", "sha256:" + "4" * 64),
        ("production_invocation_sha256", "8" * 64),
        ("retry_authority_verifier_sha256", "9" * 64),
        (
            "generation2b_sizing_replay_authority_identity",
            "sha256:" + "a" * 64,
        ),
        ("generation2b_semantic_identity", "sha256:" + "5" * 64),
        ("generation2b_artifact_identity", "sha256:" + "6" * 64),
        ("target_risk_fraction", "0.0010"),
        ("strategy_hypothesis_ids", ("WRONG",)),
        ("production_destination", Path("alternate.json")),
        ("authority_identity", "sha256:" + "b" * 64),
    ),
)
def test_any_wrong_security_or_scientific_binding_fails_closed(
    field_name: str,
    wrong_value: object,
    tmp_path: Path,
) -> None:
    authority = retry.load_generation2c_post_corrective_retry_authority()
    _copy_verification_state(tmp_path)
    object.__setattr__(authority, field_name, wrong_value)

    with pytest.raises(ValueError):
        retry.verify_generation2c_post_corrective_retry_authority(
            authority=authority,
            repository_root=tmp_path,
        )


@pytest.mark.parametrize(
    "field_name",
    (
        "predecessor_execution_claim_path",
        "corrective_contract_path",
        "retry_authority_contract_path",
        "evaluator_path",
        "production_invocation_path",
        "retry_authority_verifier_path",
    ),
)
def test_unauthorized_path_fails_closed(
    field_name: str,
    tmp_path: Path,
) -> None:
    authority = retry.load_generation2c_post_corrective_retry_authority()
    _copy_verification_state(tmp_path)
    object.__setattr__(authority, field_name, Path("unauthorized"))

    with pytest.raises(ValueError):
        retry.verify_generation2c_post_corrective_retry_authority(
            authority=authority,
            repository_root=tmp_path,
        )


@pytest.mark.parametrize(
    "path_field",
    (
        "predecessor_execution_claim_path",
        "corrective_contract_path",
        "retry_authority_contract_path",
        "evaluator_path",
        "production_invocation_path",
        "retry_authority_verifier_path",
    ),
)
def test_missing_or_mutated_authorized_bytes_fail_closed(
    path_field: str,
    tmp_path: Path,
) -> None:
    authority = retry.load_generation2c_post_corrective_retry_authority()
    _copy_verification_state(tmp_path)
    path = tmp_path / getattr(authority, path_field)
    path.write_bytes(path.read_bytes() + b"mutation")

    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        retry.verify_generation2c_post_corrective_retry_authority(
            authority=authority,
            repository_root=tmp_path,
        )


def test_missing_predecessor_claim_fails_closed(tmp_path: Path) -> None:
    authority = retry.load_generation2c_post_corrective_retry_authority()
    _copy_verification_state(tmp_path)
    (tmp_path / CLAIM_PATH).unlink()

    with pytest.raises(ValueError, match="predecessor execution claim"):
        retry.verify_generation2c_post_corrective_retry_authority(
            authority=authority,
            repository_root=tmp_path,
        )


@pytest.mark.parametrize(
    "path_field",
    (
        "external_source_authority_manifest_path",
        "execution_control_authority_manifest_path",
    ),
)
def test_mutated_bound_authority_manifest_fails_closed(
    path_field: str,
    tmp_path: Path,
) -> None:
    authority = retry.load_generation2c_post_corrective_retry_authority()
    _copy_verification_state(tmp_path)
    path = tmp_path / getattr(authority, path_field)
    document = json.loads(path.read_text(encoding="utf-8"))
    document["authorized_source_count"] = 999
    path.write_text(json.dumps(document), encoding="utf-8")

    with pytest.raises(ValueError):
        retry.verify_generation2c_post_corrective_retry_authority(
            authority=authority,
            repository_root=tmp_path,
        )


def test_existing_production_result_fails_closed(tmp_path: Path) -> None:
    authority = retry.load_generation2c_post_corrective_retry_authority()
    _copy_verification_state(tmp_path)
    result = tmp_path / RESULT_PATH
    result.parent.mkdir(parents=True, exist_ok=True)
    result.write_text("existing", encoding="utf-8")

    with pytest.raises(ValueError, match="production result already exists"):
        retry.verify_generation2c_post_corrective_retry_authority(
            authority=authority,
            repository_root=tmp_path,
        )


def test_malformed_sha256_is_rejected_by_loader(tmp_path: Path) -> None:
    document = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    document["evaluator_sha256"] = "not-a-sha256"
    document["authority_identity"] = _canonical_identity(document)
    path = tmp_path / "authority.json"
    path.write_text(json.dumps(document), encoding="utf-8")

    with pytest.raises(ValueError, match="evaluator_sha256"):
        retry.load_generation2c_post_corrective_retry_authority(path)


def test_authority_surface_cannot_execute_or_publish() -> None:
    source = Path(retry.__file__).read_text(encoding="utf-8")

    for forbidden in (
        "execute_generation2c_authorized_production",
        "invoke_generation2c_production",
        "publish_generation2c_portfolio_feasibility_result",
        "_create_execution_claim",
        "write_bytes(",
        "write_text(",
        "unlink(",
    ):
        assert forbidden not in source


def test_real_forensic_state_remains_exact() -> None:
    assert sha256(CLAIM_PATH.read_bytes()).hexdigest() == CLAIM_SHA256
    assert not RESULT_PATH.exists()
