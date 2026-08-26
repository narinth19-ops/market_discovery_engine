"""Authorized Generation-2C post-corrective attempt-2 execution boundary."""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
import os
from pathlib import Path
import re
from typing import Mapping

from .generation2c_post_corrective_retry_authority import (
    Generation2CPostCorrectiveRetryAuthority,
    verify_generation2c_post_corrective_retry_authority,
)
from .generation2c_production_invocation import (
    invoke_generation2c_production,
)


GENERATION2C_ATTEMPT2_EXECUTION_BOUNDARY_AUTHORITY_PATH = Path(
    "docs/strategy-research/generation-2c/"
    "23-attempt2-execution-boundary-authority-manifest.json"
)
GENERATION2C_ATTEMPT2_EXECUTION_BOUNDARY_AUTHORITY_NAMESPACE = (
    "MDE_GENERATION2C_ATTEMPT2_EXECUTION_BOUNDARY_AUTHORITY_V1"
)
GENERATION2C_ATTEMPT2_EXECUTION_CLAIM_NAMESPACE = (
    "MDE_GENERATION2C_POST_CORRECTIVE_ATTEMPT2_EXECUTION_CLAIM_V1"
)
GENERATION2C_ATTEMPT2_EXECUTION_CLAIM_PATH = Path(
    "results/strategy_research/generation_2c/"
    "portfolio_feasibility_execution_claim_attempt_2.json"
)

_HISTORICAL_CLAIM_PATH = Path(
    "results/strategy_research/generation_2c/"
    "portfolio_feasibility_execution_claim.json"
)
_EXPECTED_RETRY_AUTHORITY_IDENTITY = (
    "sha256:4621b4358e84e7b40fa00f70fe434cc1"
    "f45023e39d7457d7d0f7eabbf962c8da"
)
_EXPECTED_RESULT_PATH = Path(
    "results/strategy_research/generation_2c/"
    "portfolio_feasibility_result.json"
)
_EXPECTED_CONTRACT_PATH = Path(
    "docs/strategy-research/generation-2c/"
    "22-attempt2-execution-claim-and-adapter-contract.md"
)
_EXPECTED_CONTRACT_SHA256 = (
    "2d1fde90440e5c9b8a22ec47e4dd4a3c"
    "9d43a70ec20431bc9a79c2f720e71287"
)
_EXPECTED_ADAPTER_PATH = Path(
    "src/research/strategy/"
    "generation2c_post_corrective_attempt2_execution.py"
)

_BOUNDARY_FIELDS = (
    "contract_version",
    "authority_namespace",
    "contract_path",
    "contract_sha256",
    "adapter_path",
    "adapter_sha256",
    "retry_authority_identity",
    "historical_claim_path",
    "attempt2_claim_path",
    "production_destination",
    "authority_identity",
)
_RAW_SHA256 = re.compile(r"[0-9a-f]{64}\Z")
_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")


@dataclass(frozen=True)
class Generation2CAttempt2ExecutionBoundaryAuthority:
    contract_version: int
    authority_namespace: str
    contract_path: Path
    contract_sha256: str
    adapter_path: Path
    adapter_sha256: str
    retry_authority_identity: str
    historical_claim_path: Path
    attempt2_claim_path: Path
    production_destination: Path
    authority_identity: str

    def __post_init__(self) -> None:
        if self.contract_version != 1:
            raise ValueError("contract_version mismatch")
        if self.authority_namespace != (
            GENERATION2C_ATTEMPT2_EXECUTION_BOUNDARY_AUTHORITY_NAMESPACE
        ):
            raise ValueError("authority_namespace mismatch")
        exact = {
            "contract_path": _EXPECTED_CONTRACT_PATH,
            "contract_sha256": _EXPECTED_CONTRACT_SHA256,
            "adapter_path": _EXPECTED_ADAPTER_PATH,
            "retry_authority_identity": (
                _EXPECTED_RETRY_AUTHORITY_IDENTITY
            ),
            "historical_claim_path": _HISTORICAL_CLAIM_PATH,
            "attempt2_claim_path": (
                GENERATION2C_ATTEMPT2_EXECUTION_CLAIM_PATH
            ),
            "production_destination": _EXPECTED_RESULT_PATH,
        }
        for field_name, expected in exact.items():
            if getattr(self, field_name) != expected:
                raise ValueError(f"{field_name} mismatch")
        for field_name in (
            "contract_sha256",
            "adapter_sha256",
        ):
            value = getattr(self, field_name)
            if not isinstance(value, str) or _RAW_SHA256.fullmatch(value) is None:
                raise ValueError(f"{field_name} must be lowercase SHA-256")
        for field_name in (
            "retry_authority_identity",
            "authority_identity",
        ):
            value = getattr(self, field_name)
            if not isinstance(value, str) or _IDENTITY.fullmatch(value) is None:
                raise ValueError(f"{field_name} must be sha256 identity")


def compute_generation2c_attempt2_execution_boundary_authority_identity(
    document: Mapping[str, object],
) -> str:
    if not isinstance(document, Mapping):
        raise TypeError("boundary authority document must be mapping")
    if set(document) != set(_BOUNDARY_FIELDS):
        raise ValueError("boundary authority schema mismatch")
    preimage = {
        field_name: document[field_name]
        for field_name in _BOUNDARY_FIELDS
        if field_name != "authority_identity"
    }
    canonical = json.dumps(
        preimage,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    return "sha256:" + sha256(canonical).hexdigest()


def load_generation2c_attempt2_execution_boundary_authority(
    authority_path: Path = (
        GENERATION2C_ATTEMPT2_EXECUTION_BOUNDARY_AUTHORITY_PATH
    ),
) -> Generation2CAttempt2ExecutionBoundaryAuthority:
    if not isinstance(authority_path, Path):
        raise TypeError("authority_path must be Path")
    try:
        document = json.loads(authority_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("attempt-2 boundary authority unavailable") from exc
    if not isinstance(document, dict) or tuple(document) != _BOUNDARY_FIELDS:
        raise ValueError("boundary authority schema mismatch")
    expected = (
        compute_generation2c_attempt2_execution_boundary_authority_identity(
            document
        )
    )
    if document["authority_identity"] != expected:
        raise ValueError("authority_identity mismatch")
    return Generation2CAttempt2ExecutionBoundaryAuthority(
        **{
            field_name: (
                Path(document[field_name])
                if field_name.endswith("_path")
                or field_name == "production_destination"
                else document[field_name]
            )
            for field_name in _BOUNDARY_FIELDS
        }
    )


def _raw_sha256(path: Path, description: str) -> str:
    try:
        return sha256(path.read_bytes()).hexdigest()
    except OSError as exc:
        raise ValueError(f"{description} unavailable") from exc


def verify_generation2c_attempt2_execution_boundary_authority(
    *,
    authority: Generation2CAttempt2ExecutionBoundaryAuthority,
    repository_root: Path,
) -> None:
    if type(authority) is not Generation2CAttempt2ExecutionBoundaryAuthority:
        raise TypeError("boundary authority has wrong type")
    if not isinstance(repository_root, Path):
        raise TypeError("repository_root must be Path")
    authority.__post_init__()
    document = {
        field_name: (
            getattr(authority, field_name).as_posix()
            if isinstance(getattr(authority, field_name), Path)
            else getattr(authority, field_name)
        )
        for field_name in _BOUNDARY_FIELDS
    }
    observed_identity = (
        compute_generation2c_attempt2_execution_boundary_authority_identity(
            document
        )
    )
    if authority.authority_identity != observed_identity:
        raise ValueError("authority_identity mismatch")
    observed_contract = _raw_sha256(
        repository_root / authority.contract_path,
        "attempt-2 execution contract",
    )
    if observed_contract != authority.contract_sha256:
        raise ValueError("attempt-2 execution contract SHA-256 mismatch")
    observed_adapter = _raw_sha256(
        repository_root / authority.adapter_path,
        "attempt-2 execution adapter",
    )
    if observed_adapter != authority.adapter_sha256:
        raise ValueError("attempt-2 execution adapter SHA-256 mismatch")


def compute_generation2c_attempt2_execution_claim_identity(
    document: Mapping[str, object],
) -> str:
    if not isinstance(document, Mapping):
        raise TypeError("claim document must be mapping")
    if "claim_identity" not in document:
        raise ValueError("claim_identity missing")
    preimage = {
        key: value
        for key, value in document.items()
        if key != "claim_identity"
    }
    canonical = json.dumps(
        preimage,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    return "sha256:" + sha256(canonical).hexdigest()


def build_generation2c_attempt2_execution_claim_document(
    *,
    retry_authority: Generation2CPostCorrectiveRetryAuthority,
    boundary_authority: Generation2CAttempt2ExecutionBoundaryAuthority,
) -> dict[str, object]:
    if type(retry_authority) is not Generation2CPostCorrectiveRetryAuthority:
        raise TypeError("retry_authority has wrong type")
    if type(boundary_authority) is not (
        Generation2CAttempt2ExecutionBoundaryAuthority
    ):
        raise TypeError("boundary_authority has wrong type")
    if retry_authority.attempt_number != 2:
        raise ValueError("attempt_number mismatch")
    if retry_authority.authority_identity != (
        boundary_authority.retry_authority_identity
    ):
        raise ValueError("retry authority identity mismatch")
    document: dict[str, object] = {
        "attempt2_claim_destination": (
            boundary_authority.attempt2_claim_path.as_posix()
        ),
        "attempt_number": 2,
        "boundary_authority_identity": boundary_authority.authority_identity,
        "claim_contract_version": 1,
        "claim_namespace": (
            GENERATION2C_ATTEMPT2_EXECUTION_CLAIM_NAMESPACE
        ),
        "corrective_authority_identity": (
            retry_authority.corrective_authority_identity
        ),
        "evaluator_sha256": retry_authority.evaluator_sha256,
        "execution_control_authority_identity": (
            retry_authority.execution_control_authority_identity
        ),
        "external_source_authority_identity": (
            retry_authority.external_source_authority_identity
        ),
        "predecessor_claim_reuse_prohibited": True,
        "predecessor_execution_claim_sha256": (
            retry_authority.predecessor_execution_claim_sha256
        ),
        "production_destination": (
            retry_authority.production_destination.as_posix()
        ),
        "production_invocation_sha256": (
            retry_authority.production_invocation_sha256
        ),
        "retry_authority_identity": retry_authority.authority_identity,
        "claim_identity": "sha256:" + ("0" * 64),
    }
    document["claim_identity"] = (
        compute_generation2c_attempt2_execution_claim_identity(document)
    )
    return document


def _create_attempt2_execution_claim(
    *,
    retry_authority: Generation2CPostCorrectiveRetryAuthority,
    boundary_authority: Generation2CAttempt2ExecutionBoundaryAuthority,
    repository_root: Path,
) -> Path:
    if boundary_authority.attempt2_claim_path == (
        boundary_authority.historical_claim_path
    ):
        raise ValueError("attempt-2 claim path aliases historical claim")
    claim_path = repository_root / boundary_authority.attempt2_claim_path
    claim_path.parent.mkdir(parents=True, exist_ok=True)
    document = build_generation2c_attempt2_execution_claim_document(
        retry_authority=retry_authority,
        boundary_authority=boundary_authority,
    )
    canonical = json.dumps(
        document,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    fd = os.open(
        claim_path,
        os.O_WRONLY | os.O_CREAT | os.O_EXCL,
        0o644,
    )
    with os.fdopen(fd, "wb") as stream:
        stream.write(canonical)
        stream.flush()
        os.fsync(stream.fileno())
    return claim_path


def execute_generation2c_post_corrective_attempt2_production(
    authority: Generation2CPostCorrectiveRetryAuthority,
    repository_root: Path = Path("."),
):
    """Consume attempt 2, then enter the canonical production invocation."""
    if type(authority) is not Generation2CPostCorrectiveRetryAuthority:
        raise TypeError("authority has wrong type")
    if not isinstance(repository_root, Path):
        raise TypeError("repository_root must be Path")
    boundary_authority = (
        load_generation2c_attempt2_execution_boundary_authority()
    )
    verify_generation2c_attempt2_execution_boundary_authority(
        authority=boundary_authority,
        repository_root=repository_root,
    )
    verify_generation2c_post_corrective_retry_authority(
        authority=authority,
        repository_root=repository_root,
    )
    _create_attempt2_execution_claim(
        retry_authority=authority,
        boundary_authority=boundary_authority,
        repository_root=repository_root,
    )
    return invoke_generation2c_production(
        generation2b_semantic_identity=(
            authority.generation2b_semantic_identity
        ),
        generation2b_artifact_identity=(
            authority.generation2b_artifact_identity
        ),
        target_risk_fraction=authority.target_risk_fraction,
        strategy_hypothesis_ids=authority.strategy_hypothesis_ids,
        repository_root=repository_root,
    )
