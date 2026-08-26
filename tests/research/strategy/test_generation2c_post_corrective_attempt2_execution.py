from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import shutil

import pytest

from src.research.strategy import (
    generation2c_post_corrective_attempt2_execution as attempt2,
)
from src.research.strategy import (
    generation2c_post_corrective_retry_authority as retry,
)


HISTORICAL_CLAIM = Path(
    "results/strategy_research/generation_2c/"
    "portfolio_feasibility_execution_claim.json"
)
ATTEMPT2_CLAIM = Path(
    "results/strategy_research/generation_2c/"
    "portfolio_feasibility_execution_claim_attempt_2.json"
)
RESULT_PATH = Path(
    "results/strategy_research/generation_2c/"
    "portfolio_feasibility_result.json"
)
HISTORICAL_CLAIM_SHA256 = (
    "872cba67ac604587e295883a76d26fc8"
    "6c4fcf5cf73bd5777078ef884b2c68a2"
)
RETRY_IDENTITY = (
    "sha256:4621b4358e84e7b40fa00f70fe434cc1"
    "f45023e39d7457d7d0f7eabbf962c8da"
)


def _authority():
    return retry.load_generation2c_post_corrective_retry_authority()


def _stub_verification(monkeypatch: pytest.MonkeyPatch) -> None:
    boundary = (
        attempt2.load_generation2c_attempt2_execution_boundary_authority()
    )
    monkeypatch.setattr(
        attempt2,
        "load_generation2c_attempt2_execution_boundary_authority",
        lambda: boundary,
    )
    monkeypatch.setattr(
        attempt2,
        "verify_generation2c_attempt2_execution_boundary_authority",
        lambda **kwargs: None,
    )
    monkeypatch.setattr(
        attempt2,
        "verify_generation2c_post_corrective_retry_authority",
        lambda **kwargs: None,
    )


def test_public_surface_and_paths_are_exact_and_distinct() -> None:
    assert attempt2.GENERATION2C_ATTEMPT2_EXECUTION_CLAIM_PATH == (
        ATTEMPT2_CLAIM
    )
    assert attempt2.GENERATION2C_ATTEMPT2_EXECUTION_CLAIM_PATH != (
        HISTORICAL_CLAIM
    )
    assert hasattr(
        attempt2,
        "execute_generation2c_post_corrective_attempt2_production",
    )


def test_attempt2_claim_identity_is_deterministic_and_exact() -> None:
    authority = _authority()
    boundary = (
        attempt2.load_generation2c_attempt2_execution_boundary_authority()
    )

    first = attempt2.build_generation2c_attempt2_execution_claim_document(
        retry_authority=authority,
        boundary_authority=boundary,
    )
    second = attempt2.build_generation2c_attempt2_execution_claim_document(
        retry_authority=authority,
        boundary_authority=boundary,
    )
    preimage = {
        key: value for key, value in first.items() if key != "claim_identity"
    }
    canonical = json.dumps(
        preimage,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

    assert first == second
    assert first["claim_identity"] == (
        "sha256:" + sha256(canonical).hexdigest()
    )
    assert first["attempt_number"] == 2
    assert first["retry_authority_identity"] == RETRY_IDENTITY
    assert first["predecessor_execution_claim_sha256"] == (
        HISTORICAL_CLAIM_SHA256
    )
    assert first["predecessor_claim_reuse_prohibited"] is True
    assert first["attempt2_claim_destination"] == ATTEMPT2_CLAIM.as_posix()
    assert first["production_destination"] == RESULT_PATH.as_posix()


def test_boundary_authority_identity_is_canonical_and_deterministic() -> None:
    path = (
        attempt2.GENERATION2C_ATTEMPT2_EXECUTION_BOUNDARY_AUTHORITY_PATH
    )
    document = json.loads(path.read_text(encoding="utf-8"))

    first = (
        attempt2.
        compute_generation2c_attempt2_execution_boundary_authority_identity(
            document
        )
    )
    second = (
        attempt2.
        compute_generation2c_attempt2_execution_boundary_authority_identity(
            json.loads(path.read_text(encoding="utf-8"))
        )
    )

    assert first == second == document["authority_identity"]


def test_boundary_authority_verifies_exact_contract_and_adapter_bytes(
    tmp_path: Path,
) -> None:
    authority = (
        attempt2.load_generation2c_attempt2_execution_boundary_authority()
    )
    for path in (authority.contract_path, authority.adapter_path):
        target = tmp_path / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)

    attempt2.verify_generation2c_attempt2_execution_boundary_authority(
        authority=authority,
        repository_root=tmp_path,
    )


@pytest.mark.parametrize("path_field", ("contract_path", "adapter_path"))
def test_boundary_authority_rejects_mutated_source_bytes(
    path_field: str,
    tmp_path: Path,
) -> None:
    authority = (
        attempt2.load_generation2c_attempt2_execution_boundary_authority()
    )
    for path in (authority.contract_path, authority.adapter_path):
        target = tmp_path / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
    mutated = tmp_path / getattr(authority, path_field)
    mutated.write_bytes(mutated.read_bytes() + b"mutation")

    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        attempt2.verify_generation2c_attempt2_execution_boundary_authority(
            authority=authority,
            repository_root=tmp_path,
        )


def test_boundary_authority_rejects_mutated_identity(tmp_path: Path) -> None:
    authority = (
        attempt2.load_generation2c_attempt2_execution_boundary_authority()
    )
    object.__setattr__(authority, "authority_identity", "sha256:" + "0" * 64)

    with pytest.raises(ValueError, match="authority_identity"):
        attempt2.verify_generation2c_attempt2_execution_boundary_authority(
            authority=authority,
            repository_root=tmp_path,
        )


def test_adapter_verifies_then_claims_then_invokes(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    authority = _authority()
    events: list[str] = []
    historical = tmp_path / HISTORICAL_CLAIM
    historical.parent.mkdir(parents=True)
    historical.write_bytes(HISTORICAL_CLAIM.read_bytes())
    before = historical.read_bytes()

    boundary = (
        attempt2.load_generation2c_attempt2_execution_boundary_authority()
    )
    monkeypatch.setattr(
        attempt2,
        "load_generation2c_attempt2_execution_boundary_authority",
        lambda: events.append("boundary-load") or boundary,
    )
    monkeypatch.setattr(
        attempt2,
        "verify_generation2c_attempt2_execution_boundary_authority",
        lambda **kwargs: events.append("boundary-verify"),
    )
    monkeypatch.setattr(
        attempt2,
        "verify_generation2c_post_corrective_retry_authority",
        lambda **kwargs: events.append("retry-verify"),
    )

    def fake_invocation(**kwargs):
        assert (tmp_path / ATTEMPT2_CLAIM).exists()
        events.append("invoke")
        return object()

    monkeypatch.setattr(
        attempt2,
        "invoke_generation2c_production",
        fake_invocation,
    )

    attempt2.execute_generation2c_post_corrective_attempt2_production(
        authority,
        repository_root=tmp_path,
    )

    assert events == [
        "boundary-load",
        "boundary-verify",
        "retry-verify",
        "invoke",
    ]
    assert historical.read_bytes() == before


def test_claim_is_canonical_and_binds_exact_context(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    authority = _authority()
    _stub_verification(monkeypatch)
    monkeypatch.setattr(
        attempt2,
        "invoke_generation2c_production",
        lambda **kwargs: object(),
    )

    attempt2.execute_generation2c_post_corrective_attempt2_production(
        authority,
        repository_root=tmp_path,
    )

    raw = (tmp_path / ATTEMPT2_CLAIM).read_bytes()
    document = json.loads(raw)
    assert raw == json.dumps(
        document,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    assert document["attempt_number"] == 2
    assert document["retry_authority_identity"] == authority.authority_identity
    assert document["corrective_authority_identity"] == (
        authority.corrective_authority_identity
    )
    assert document["execution_control_authority_identity"] == (
        authority.execution_control_authority_identity
    )
    assert document["evaluator_sha256"] == authority.evaluator_sha256
    assert document["production_invocation_sha256"] == (
        authority.production_invocation_sha256
    )


def test_existing_attempt2_claim_blocks_before_invocation(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    authority = _authority()
    _stub_verification(monkeypatch)
    claim = tmp_path / ATTEMPT2_CLAIM
    claim.parent.mkdir(parents=True)
    claim.write_text("existing", encoding="utf-8")
    invoked: list[str] = []
    monkeypatch.setattr(
        attempt2,
        "invoke_generation2c_production",
        lambda **kwargs: invoked.append("invoke"),
    )

    with pytest.raises(FileExistsError):
        attempt2.execute_generation2c_post_corrective_attempt2_production(
            authority,
            repository_root=tmp_path,
        )

    assert claim.read_text(encoding="utf-8") == "existing"
    assert invoked == []


def test_failed_invocation_consumes_attempt2_claim(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    authority = _authority()
    _stub_verification(monkeypatch)

    def fail(**kwargs):
        raise RuntimeError("isolated production failure")

    monkeypatch.setattr(attempt2, "invoke_generation2c_production", fail)

    with pytest.raises(RuntimeError, match="isolated production failure"):
        attempt2.execute_generation2c_post_corrective_attempt2_production(
            authority,
            repository_root=tmp_path,
        )

    assert (tmp_path / ATTEMPT2_CLAIM).exists()
    with pytest.raises(FileExistsError):
        attempt2.execute_generation2c_post_corrective_attempt2_production(
            authority,
            repository_root=tmp_path,
        )


def test_authority_failure_prevents_claim_and_invocation(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    authority = _authority()
    invoked: list[str] = []
    monkeypatch.setattr(
        attempt2,
        "load_generation2c_attempt2_execution_boundary_authority",
        lambda: object(),
    )
    monkeypatch.setattr(
        attempt2,
        "verify_generation2c_attempt2_execution_boundary_authority",
        lambda **kwargs: None,
    )
    monkeypatch.setattr(
        attempt2,
        "verify_generation2c_post_corrective_retry_authority",
        lambda **kwargs: (_ for _ in ()).throw(ValueError("retry rejected")),
    )
    monkeypatch.setattr(
        attempt2,
        "invoke_generation2c_production",
        lambda **kwargs: invoked.append("invoke"),
    )

    with pytest.raises(ValueError, match="retry rejected"):
        attempt2.execute_generation2c_post_corrective_attempt2_production(
            authority,
            repository_root=tmp_path,
        )

    assert not (tmp_path / ATTEMPT2_CLAIM).exists()
    assert not (tmp_path / RESULT_PATH).exists()
    assert invoked == []


def test_wrong_authority_type_fails_before_any_mutation(tmp_path: Path) -> None:
    with pytest.raises(TypeError):
        attempt2.execute_generation2c_post_corrective_attempt2_production(
            object(),
            repository_root=tmp_path,
        )
    assert not (tmp_path / ATTEMPT2_CLAIM).exists()


def test_invocation_receives_only_retry_authorized_science(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    authority = _authority()
    _stub_verification(monkeypatch)
    observed: dict[str, object] = {}
    monkeypatch.setattr(
        attempt2,
        "invoke_generation2c_production",
        lambda **kwargs: observed.update(kwargs) or object(),
    )

    attempt2.execute_generation2c_post_corrective_attempt2_production(
        authority,
        repository_root=tmp_path,
    )

    assert observed == {
        "generation2b_semantic_identity": (
            authority.generation2b_semantic_identity
        ),
        "generation2b_artifact_identity": (
            authority.generation2b_artifact_identity
        ),
        "target_risk_fraction": authority.target_risk_fraction,
        "strategy_hypothesis_ids": authority.strategy_hypothesis_ids,
        "repository_root": tmp_path,
    }


def test_real_production_state_remains_untouched() -> None:
    assert sha256(HISTORICAL_CLAIM.read_bytes()).hexdigest() == (
        HISTORICAL_CLAIM_SHA256
    )
    assert not ATTEMPT2_CLAIM.exists()
    assert not RESULT_PATH.exists()
