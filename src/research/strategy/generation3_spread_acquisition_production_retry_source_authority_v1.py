"""Post-commit raw-byte source authority for Generation-3 production retry.

This module removes Git-HEAD identity from the production retry trust root.

It verifies exact immutable predecessor source bytes for M156, M157, and M158,
together with the frozen scientific retry authority and canonical destinations.

Importing this module performs no network access and executes no retry.
"""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
from typing import Mapping


GENERATION3_PRODUCTION_RETRY_SOURCE_AUTHORITY_PATH = Path(
    "docs/strategy-research/generation-3/"
    "159-generation-3-spread-acquisition-production-"
    "retry-source-authority-v1.json"
)

GENERATION3_PRODUCTION_RETRY_SOURCE_AUTHORITY_NAMESPACE = (
    "MDE_GENERATION3_SPREAD_ACQUISITION_"
    "PRODUCTION_RETRY_SOURCE_AUTHORITY_V1"
)

_EXPECTED_SOURCES = (
    {
        "path": (
            "src/research/strategy/"
            "generation3_spread_acquisition_"
            "controlled_retry_execution_v1.py"
        ),
        "sha256": (
            "1d6aaa883c2c8e9fb8d0d86a5ec2f5d"
            "c6cdada908fe871de0e610cb938ccc06d"
        ),
    },
    {
        "path": (
            "src/research/strategy/"
            "generation3_spread_acquisition_"
            "production_retry_invocation_v1.py"
        ),
        "sha256": (
            "69162cfd6be6d71cb523695c110568aa"
            "db352e8186776b02bc123c017d836a2b"
        ),
    },
    {
        "path": (
            "src/research/strategy/"
            "generation3_spread_acquisition_"
            "production_retry_pre_execution_gate_v1.py"
        ),
        "sha256": (
            "e362b710cd3211dbee56ad151d713963"
            "63767af2d2918446de51cda5ef032db3"
        ),
    },
)

_EXPECTED_M154_AUTHORITY_IDENTITY = (
    "sha256:"
    "5ae6ec9a2a05b7dfdd2554fbd6b22a8399591bcd455c65d445fc7402ca8e5149"
)

_EXPECTED_M152_MANIFEST_SHA256 = (
    "5d6ff98492e69deed1e265331bf4c2b16501707ff85842c095e8133b0c975cc7"
)

_EXPECTED_RETRY_CELL_COUNT = 8907
_EXPECTED_CELL_SCOPE = "EXACT_RETRY_UNIVERSE_ONLY"

_EXPECTED_RETRY_MANIFEST_PATH = (
    "data/external/generation3/empirical_spread/"
    "multiperiod_retry_v1/acquisition_manifest.jsonl"
)

_EXPECTED_RETRY_RESULT_PATH = (
    "results/strategy_research/generation_3/"
    "155-generation-3-spread-acquisition-"
    "controlled-retry-execution-v1.json"
)

_SHA256 = re.compile(r"[0-9a-f]{64}\Z")
_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")


@dataclass(frozen=True)
class Generation3ProductionRetrySourceAuthority:
    contract_version: int
    authority_namespace: str
    authorized_source_count: int
    authorized_sources: tuple[dict[str, str], ...]
    m154_authority_identity: str
    m152_manifest_sha256: str
    authorized_retry_cell_count: int
    authorized_cell_scope: str
    retry_manifest_path: str
    retry_result_path: str
    network_retry_authorized: bool
    representativeness_assessment_authorized: bool
    spread_distribution_computation_authorized: bool
    economic_evaluation_authorized: bool
    authority_identity: str

    def __post_init__(self) -> None:
        if self.contract_version != 1:
            raise ValueError("contract_version must be 1")

        if (
            self.authority_namespace
            != GENERATION3_PRODUCTION_RETRY_SOURCE_AUTHORITY_NAMESPACE
        ):
            raise ValueError("authority_namespace mismatch")

        if self.authorized_source_count != 3:
            raise ValueError("authorized_source_count must be 3")

        if len(self.authorized_sources) != 3:
            raise ValueError(
                "authorized_sources must contain exactly three sources"
            )

        if self.authorized_sources != _EXPECTED_SOURCES:
            raise ValueError("authorized source inventory mismatch")

        for row in self.authorized_sources:
            if tuple(row) != ("path", "sha256"):
                raise ValueError("authorized source row schema mismatch")

            digest = row["sha256"]

            if (
                not isinstance(digest, str)
                or _SHA256.fullmatch(digest) is None
            ):
                raise ValueError(
                    "authorized source sha256 must be lowercase 64-hex"
                )

        if self.m154_authority_identity != _EXPECTED_M154_AUTHORITY_IDENTITY:
            raise ValueError("M154 authority identity mismatch")

        if self.m152_manifest_sha256 != _EXPECTED_M152_MANIFEST_SHA256:
            raise ValueError("M152 manifest SHA-256 mismatch")

        if self.authorized_retry_cell_count != _EXPECTED_RETRY_CELL_COUNT:
            raise ValueError("authorized retry cell count mismatch")

        if self.authorized_cell_scope != _EXPECTED_CELL_SCOPE:
            raise ValueError("authorized cell scope mismatch")

        if self.retry_manifest_path != _EXPECTED_RETRY_MANIFEST_PATH:
            raise ValueError("retry manifest path mismatch")

        if self.retry_result_path != _EXPECTED_RETRY_RESULT_PATH:
            raise ValueError("retry result path mismatch")

        if self.network_retry_authorized is not True:
            raise ValueError("network retry must be authorized")

        if self.representativeness_assessment_authorized is not False:
            raise ValueError(
                "representativeness assessment must not be authorized"
            )

        if self.spread_distribution_computation_authorized is not False:
            raise ValueError(
                "spread distribution computation must not be authorized"
            )

        if self.economic_evaluation_authorized is not False:
            raise ValueError(
                "economic evaluation must not be authorized"
            )

        if (
            not isinstance(self.authority_identity, str)
            or _IDENTITY.fullmatch(self.authority_identity) is None
        ):
            raise ValueError(
                "authority_identity must be canonical SHA-256 identity"
            )


def _compute_authority_identity(
    *,
    contract_version: int,
    authority_namespace: str,
    authorized_source_count: int,
    authorized_sources: tuple[dict[str, str], ...],
    m154_authority_identity: str,
    m152_manifest_sha256: str,
    authorized_retry_cell_count: int,
    authorized_cell_scope: str,
    retry_manifest_path: str,
    retry_result_path: str,
    network_retry_authorized: bool,
    representativeness_assessment_authorized: bool,
    spread_distribution_computation_authorized: bool,
    economic_evaluation_authorized: bool,
) -> str:
    preimage = {
        "contract_version": contract_version,
        "authority_namespace": authority_namespace,
        "authorized_source_count": authorized_source_count,
        "authorized_sources": list(authorized_sources),
        "m154_authority_identity": m154_authority_identity,
        "m152_manifest_sha256": m152_manifest_sha256,
        "authorized_retry_cell_count": authorized_retry_cell_count,
        "authorized_cell_scope": authorized_cell_scope,
        "retry_manifest_path": retry_manifest_path,
        "retry_result_path": retry_result_path,
        "network_retry_authorized": network_retry_authorized,
        "representativeness_assessment_authorized": (
            representativeness_assessment_authorized
        ),
        "spread_distribution_computation_authorized": (
            spread_distribution_computation_authorized
        ),
        "economic_evaluation_authorized": (
            economic_evaluation_authorized
        ),
    }

    canonical = json.dumps(
        preimage,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

    return "sha256:" + sha256(canonical).hexdigest()


def load_generation3_production_retry_source_authority_v1(
    authority_path: Path = (
        GENERATION3_PRODUCTION_RETRY_SOURCE_AUTHORITY_PATH
    ),
) -> Generation3ProductionRetrySourceAuthority:
    if not isinstance(authority_path, Path):
        raise TypeError("authority_path must be Path")

    try:
        document = json.loads(
            authority_path.read_text(encoding="utf-8")
        )
    except (
        OSError,
        UnicodeDecodeError,
        json.JSONDecodeError,
    ) as exc:
        raise ValueError(
            "Generation-3 production retry source authority "
            "unavailable or invalid"
        ) from exc

    if not isinstance(document, Mapping):
        raise ValueError(
            "Generation-3 production retry source authority "
            "must be JSON object"
        )

    expected_keys = (
        "contract_version",
        "authority_namespace",
        "authorized_source_count",
        "authorized_sources",
        "m154_authority_identity",
        "m152_manifest_sha256",
        "authorized_retry_cell_count",
        "authorized_cell_scope",
        "retry_manifest_path",
        "retry_result_path",
        "network_retry_authorized",
        "representativeness_assessment_authorized",
        "spread_distribution_computation_authorized",
        "economic_evaluation_authorized",
        "authority_identity",
    )

    if tuple(document) != expected_keys:
        raise ValueError(
            "Generation-3 production retry source authority "
            "schema mismatch"
        )

    raw_sources = document["authorized_sources"]

    if not isinstance(raw_sources, list):
        raise ValueError("authorized_sources must be list")

    sources = tuple(
        dict(row) if isinstance(row, Mapping) else {}
        for row in raw_sources
    )

    authority = Generation3ProductionRetrySourceAuthority(
        contract_version=document["contract_version"],
        authority_namespace=document["authority_namespace"],
        authorized_source_count=document["authorized_source_count"],
        authorized_sources=sources,
        m154_authority_identity=document["m154_authority_identity"],
        m152_manifest_sha256=document["m152_manifest_sha256"],
        authorized_retry_cell_count=document[
            "authorized_retry_cell_count"
        ],
        authorized_cell_scope=document["authorized_cell_scope"],
        retry_manifest_path=document["retry_manifest_path"],
        retry_result_path=document["retry_result_path"],
        network_retry_authorized=document[
            "network_retry_authorized"
        ],
        representativeness_assessment_authorized=document[
            "representativeness_assessment_authorized"
        ],
        spread_distribution_computation_authorized=document[
            "spread_distribution_computation_authorized"
        ],
        economic_evaluation_authorized=document[
            "economic_evaluation_authorized"
        ],
        authority_identity=document["authority_identity"],
    )

    expected_identity = _compute_authority_identity(
        contract_version=authority.contract_version,
        authority_namespace=authority.authority_namespace,
        authorized_source_count=authority.authorized_source_count,
        authorized_sources=authority.authorized_sources,
        m154_authority_identity=authority.m154_authority_identity,
        m152_manifest_sha256=authority.m152_manifest_sha256,
        authorized_retry_cell_count=authority.authorized_retry_cell_count,
        authorized_cell_scope=authority.authorized_cell_scope,
        retry_manifest_path=authority.retry_manifest_path,
        retry_result_path=authority.retry_result_path,
        network_retry_authorized=authority.network_retry_authorized,
        representativeness_assessment_authorized=(
            authority.representativeness_assessment_authorized
        ),
        spread_distribution_computation_authorized=(
            authority.spread_distribution_computation_authorized
        ),
        economic_evaluation_authorized=(
            authority.economic_evaluation_authorized
        ),
    )

    if authority.authority_identity != expected_identity:
        raise ValueError(
            "Generation-3 production retry source authority "
            "identity mismatch"
        )

    return authority


def verify_generation3_production_retry_source_authority_v1(
    *,
    authority: Generation3ProductionRetrySourceAuthority,
    repository_root: Path,
) -> None:
    if type(authority) is not Generation3ProductionRetrySourceAuthority:
        raise TypeError(
            "authority must be "
            "Generation3ProductionRetrySourceAuthority"
        )

    if not isinstance(repository_root, Path):
        raise TypeError("repository_root must be Path")

    if authority.authorized_source_count != 3:
        raise ValueError("authorized source count mismatch")

    if authority.authorized_sources != _EXPECTED_SOURCES:
        raise ValueError("authorized source inventory mismatch")

    for row in authority.authorized_sources:
        relative_path = Path(row["path"])
        source_path = repository_root / relative_path

        try:
            source_bytes = source_path.read_bytes()
        except OSError as exc:
            raise ValueError(
                f"authorized production retry source unavailable: "
                f"{relative_path}"
            ) from exc

        observed = sha256(source_bytes).hexdigest()

        if observed != row["sha256"]:
            raise ValueError(
                f"production retry source SHA-256 mismatch: "
                f"{relative_path}"
            )
