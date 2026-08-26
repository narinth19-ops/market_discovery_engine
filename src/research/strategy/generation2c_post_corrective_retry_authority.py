"""Verify authority for a post-corrective Generation-2C retry."""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
from typing import Mapping

from .generation2c_execution_control_source_authority import (
    load_generation2c_execution_control_source_authority,
)
from .generation2c_external_production_source_authority import (
    load_generation2c_external_production_source_authority,
)


GENERATION2C_POST_CORRECTIVE_RETRY_AUTHORITY_PATH = Path(
    "docs/strategy-research/generation-2c/"
    "21-post-corrective-retry-authority-manifest.json"
)

GENERATION2C_POST_CORRECTIVE_RETRY_AUTHORITY_NAMESPACE = (
    "MDE_GENERATION2C_POST_CORRECTIVE_RETRY_AUTHORITY_V1"
)

_EXPECTED = {
    "contract_version": 1,
    "authority_namespace": (
        GENERATION2C_POST_CORRECTIVE_RETRY_AUTHORITY_NAMESPACE
    ),
    "attempt_number": 2,
    "authorization_disposition": (
        "AUTHORIZED_FOR_POST_CORRECTIVE_RETRY"
    ),
    "predecessor_attempt_disposition": (
        "TERMINATED_PERFORMANCE_DEFECT"
    ),
    "predecessor_execution_claim_path": (
        "results/strategy_research/generation_2c/"
        "portfolio_feasibility_execution_claim.json"
    ),
    "predecessor_execution_claim_sha256": (
        "872cba67ac604587e295883a76d26fc8"
        "6c4fcf5cf73bd5777078ef884b2c68a2"
    ),
    "predecessor_claim_reuse_prohibited": True,
    "corrective_contract_path": (
        "docs/strategy-research/generation-2c/"
        "19-concurrent-exposure-corrective-authority-contract.md"
    ),
    "corrective_contract_sha256": (
        "37b81c54384757f9a854a0dc0106c3a7"
        "981bdd2fac782fbedad4c10320d2811c"
    ),
    "corrective_authority_identity": (
        "sha256:53da07d8663d6e05a62e442e4e5388b4"
        "c349ff9883e4b3e922eceb9ff1e75b98"
    ),
    "retry_authority_contract_path": (
        "docs/strategy-research/generation-2c/"
        "20-post-corrective-production-retry-authority-contract.md"
    ),
    "retry_authority_contract_sha256": (
        "3c015fd2b5dfc0bfc65f8a87a149ef90"
        "0f3286448d06e50e52655dc7e0cd4176"
    ),
    "evaluator_path": (
        "src/research/strategy/"
        "generation2c_portfolio_feasibility_evaluator.py"
    ),
    "evaluator_sha256": (
        "4660d35099ce72904ecda94240bc69ec"
        "e70d72a8bec39d0cdd1f04c582aad3a7"
    ),
    "external_source_authority_manifest_path": (
        "docs/strategy-research/generation-2c/"
        "16-production-source-authority-manifest.json"
    ),
    "external_source_authority_identity": (
        "sha256:53da07d8663d6e05a62e442e4e5388b4"
        "c349ff9883e4b3e922eceb9ff1e75b98"
    ),
    "execution_control_authority_manifest_path": (
        "docs/strategy-research/generation-2c/"
        "17-execution-control-source-authority-manifest.json"
    ),
    "execution_control_authority_identity": (
        "sha256:e75facf592bd36aecbbe1e3d51f05b69"
        "d1227b55ccf88da0139fdeeb8514d518"
    ),
    "production_invocation_path": (
        "src/research/strategy/generation2c_production_invocation.py"
    ),
    "production_invocation_sha256": (
        "90f56cf0dc47adf9dc799a7687eeb1c0"
        "979c1c0bf2db51c369d28b1e2396f697"
    ),
    "retry_authority_verifier_path": (
        "src/research/strategy/"
        "generation2c_post_corrective_retry_authority.py"
    ),
    "generation2b_sizing_replay_authority_identity": (
        "sha256:5295da97f54d18f8d9fdc648d6bfcc57"
        "b6a6ddc0a207781617612b632a685e81"
    ),
    "generation2b_semantic_identity": (
        "sha256:4afa59595084a5cf4065dcb38e4216f"
        "bd5916cb507a52ec3186bae403dad7393"
    ),
    "generation2b_artifact_identity": (
        "sha256:2b1fe1fa2fb312d3a1271fe7434935e8"
        "b829b723edd647ab0ebb24371daec31f"
    ),
    "target_risk_fraction": "0.001",
    "strategy_hypothesis_ids": (
        "STRAT_G1_0001_V1",
        "STRAT_G1_0013_V1",
        "STRAT_G1_0002_V1",
        "STRAT_G1_0016_V1",
        "STRAT_G1_0019_V1",
        "STRAT_G1_0024_V1",
        "STRAT_G1_0027_V1",
        "STRAT_G1_0023_V1",
        "STRAT_G1_0022_V1",
    ),
    "production_destination": (
        "results/strategy_research/generation_2c/"
        "portfolio_feasibility_result.json"
    ),
}

_FIELD_NAMES = (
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

_RAW_SHA256 = re.compile(r"[0-9a-f]{64}\Z")
_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")


@dataclass(frozen=True)
class Generation2CPostCorrectiveRetryAuthority:
    contract_version: int
    authority_namespace: str
    attempt_number: int
    authorization_disposition: str
    predecessor_attempt_disposition: str
    predecessor_execution_claim_path: Path
    predecessor_execution_claim_sha256: str
    predecessor_claim_reuse_prohibited: bool
    corrective_contract_path: Path
    corrective_contract_sha256: str
    corrective_authority_identity: str
    retry_authority_contract_path: Path
    retry_authority_contract_sha256: str
    evaluator_path: Path
    evaluator_sha256: str
    external_source_authority_manifest_path: Path
    external_source_authority_identity: str
    execution_control_authority_manifest_path: Path
    execution_control_authority_identity: str
    production_invocation_path: Path
    production_invocation_sha256: str
    retry_authority_verifier_path: Path
    retry_authority_verifier_sha256: str
    generation2b_sizing_replay_authority_identity: str
    generation2b_semantic_identity: str
    generation2b_artifact_identity: str
    target_risk_fraction: str
    strategy_hypothesis_ids: tuple[str, ...]
    production_destination: Path
    authority_identity: str

    def __post_init__(self) -> None:
        _verify_exact_authority(self)


def compute_generation2c_post_corrective_retry_authority_identity(
    document: Mapping[str, object],
) -> str:
    if not isinstance(document, Mapping):
        raise TypeError("authority document must be mapping")

    if set(document) != set(_FIELD_NAMES):
        raise ValueError("authority document schema mismatch")

    preimage = {
        field_name: document[field_name]
        for field_name in _FIELD_NAMES
        if field_name != "authority_identity"
    }
    canonical = json.dumps(
        preimage,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    return "sha256:" + sha256(canonical).hexdigest()


def _verify_exact_authority(
    authority: Generation2CPostCorrectiveRetryAuthority,
) -> None:
    for field_name, expected in _EXPECTED.items():
        observed = getattr(authority, field_name)
        if isinstance(observed, Path):
            observed = observed.as_posix()
        if observed != expected:
            raise ValueError(f"{field_name} mismatch")

    for field_name in (
        "predecessor_execution_claim_sha256",
        "corrective_contract_sha256",
        "retry_authority_contract_sha256",
        "evaluator_sha256",
        "production_invocation_sha256",
        "retry_authority_verifier_sha256",
    ):
        value = getattr(authority, field_name)
        if not isinstance(value, str) or _RAW_SHA256.fullmatch(value) is None:
            raise ValueError(f"{field_name} must be lowercase SHA-256")

    for field_name in (
        "corrective_authority_identity",
        "external_source_authority_identity",
        "execution_control_authority_identity",
        "generation2b_sizing_replay_authority_identity",
        "generation2b_semantic_identity",
        "generation2b_artifact_identity",
        "authority_identity",
    ):
        value = getattr(authority, field_name)
        if not isinstance(value, str) or _IDENTITY.fullmatch(value) is None:
            raise ValueError(f"{field_name} must be sha256 identity")

    document = {
        field_name: (
            getattr(authority, field_name).as_posix()
            if isinstance(getattr(authority, field_name), Path)
            else list(getattr(authority, field_name))
            if field_name == "strategy_hypothesis_ids"
            else getattr(authority, field_name)
        )
        for field_name in _FIELD_NAMES
    }
    expected_identity = (
        compute_generation2c_post_corrective_retry_authority_identity(
            document
        )
    )
    if authority.authority_identity != expected_identity:
        raise ValueError("authority_identity mismatch")


def load_generation2c_post_corrective_retry_authority(
    authority_path: Path = (
        GENERATION2C_POST_CORRECTIVE_RETRY_AUTHORITY_PATH
    ),
) -> Generation2CPostCorrectiveRetryAuthority:
    if not isinstance(authority_path, Path):
        raise TypeError("authority_path must be Path")

    try:
        document = json.loads(authority_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("retry authority unavailable or invalid") from exc

    if not isinstance(document, dict) or tuple(document) != _FIELD_NAMES:
        raise ValueError("authority document schema mismatch")

    expected_identity = (
        compute_generation2c_post_corrective_retry_authority_identity(
            document
        )
    )
    if document["authority_identity"] != expected_identity:
        raise ValueError("authority_identity mismatch")

    authority = Generation2CPostCorrectiveRetryAuthority(
        **{
            field_name: (
                Path(document[field_name])
                if field_name.endswith("_path")
                or field_name == "production_destination"
                else tuple(document[field_name])
                if field_name == "strategy_hypothesis_ids"
                else document[field_name]
            )
            for field_name in _FIELD_NAMES
        }
    )
    return authority


def _file_sha256(path: Path, description: str) -> str:
    try:
        return sha256(path.read_bytes()).hexdigest()
    except OSError as exc:
        raise ValueError(f"{description} unavailable") from exc


def verify_generation2c_post_corrective_retry_authority(
    *,
    authority: Generation2CPostCorrectiveRetryAuthority,
    repository_root: Path,
) -> None:
    if type(authority) is not Generation2CPostCorrectiveRetryAuthority:
        raise TypeError("authority has wrong type")
    if not isinstance(repository_root, Path):
        raise TypeError("repository_root must be Path")

    _verify_exact_authority(authority)

    checks = (
        (
            authority.predecessor_execution_claim_path,
            authority.predecessor_execution_claim_sha256,
            "predecessor execution claim",
        ),
        (
            authority.corrective_contract_path,
            authority.corrective_contract_sha256,
            "corrective contract",
        ),
        (
            authority.retry_authority_contract_path,
            authority.retry_authority_contract_sha256,
            "retry authority contract",
        ),
        (
            authority.evaluator_path,
            authority.evaluator_sha256,
            "corrected evaluator",
        ),
        (
            authority.production_invocation_path,
            authority.production_invocation_sha256,
            "production invocation",
        ),
        (
            authority.retry_authority_verifier_path,
            authority.retry_authority_verifier_sha256,
            "retry authority verifier",
        ),
    )
    for relative_path, expected_sha256, description in checks:
        observed = _file_sha256(
            repository_root / relative_path,
            description,
        )
        if observed != expected_sha256:
            raise ValueError(f"{description} SHA-256 mismatch")

    external_authority = (
        load_generation2c_external_production_source_authority(
            repository_root
            / authority.external_source_authority_manifest_path
        )
    )
    if external_authority.authority_identity != (
        authority.external_source_authority_identity
    ):
        raise ValueError("external source authority identity mismatch")

    control_authority = (
        load_generation2c_execution_control_source_authority(
            repository_root
            / authority.execution_control_authority_manifest_path
        )
    )
    if control_authority.authority_identity != (
        authority.execution_control_authority_identity
    ):
        raise ValueError("execution-control authority identity mismatch")

    result_path = repository_root / authority.production_destination
    if result_path.exists():
        raise ValueError("production result already exists")
