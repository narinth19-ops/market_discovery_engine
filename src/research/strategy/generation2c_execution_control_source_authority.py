"""External raw-byte authority for Generation-2C execution-control sources."""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re


GENERATION2C_EXECUTION_CONTROL_SOURCE_AUTHORITY_PATH = Path(
    "docs/strategy-research/generation-2c/"
    "17-execution-control-source-authority-manifest.json"
)

GENERATION2C_EXECUTION_CONTROL_SOURCE_AUTHORITY_NAMESPACE = (
    "MDE_GENERATION2C_EXECUTION_CONTROL_SOURCE_AUTHORITY_V1"
)

_EXPECTED_PATHS = (
    "src/research/strategy/"
    "generation2c_production_release_preflight_authority.py",
    "src/research/strategy/"
    "generation2c_one_time_production_execution_authorization.py",
    "src/research/strategy/"
    "generation2c_authorized_execution_adapter.py",
)

_SHA256 = re.compile(r"[0-9a-f]{64}\Z")
_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")


@dataclass(frozen=True)
class Generation2CExecutionControlSourceAuthority:
    contract_version: int
    authority_namespace: str
    authorized_source_count: int
    authorized_sources: tuple[dict[str, str], ...]
    authority_identity: str

    def __post_init__(self) -> None:
        if self.contract_version != 1:
            raise ValueError("contract_version must be 1")

        if self.authority_namespace != (
            GENERATION2C_EXECUTION_CONTROL_SOURCE_AUTHORITY_NAMESPACE
        ):
            raise ValueError("authority_namespace mismatch")

        if self.authorized_source_count != 3:
            raise ValueError("authorized_source_count must be 3")

        if len(self.authorized_sources) != 3:
            raise ValueError(
                "authorized_sources must contain exactly three sources"
            )

        if tuple(
            row["path"] for row in self.authorized_sources
        ) != _EXPECTED_PATHS:
            raise ValueError("authorized source paths mismatch")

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

        if (
            not isinstance(self.authority_identity, str)
            or _IDENTITY.fullmatch(self.authority_identity) is None
        ):
            raise ValueError("authority_identity must be sha256 identity")


def _compute_identity(
    *,
    contract_version: int,
    authority_namespace: str,
    authorized_source_count: int,
    authorized_sources: tuple[dict[str, str], ...],
) -> str:
    preimage = {
        "authority_namespace": authority_namespace,
        "authorized_source_count": authorized_source_count,
        "authorized_sources": list(authorized_sources),
        "contract_version": contract_version,
    }

    canonical = json.dumps(
        preimage,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

    return "sha256:" + sha256(canonical).hexdigest()


def load_generation2c_execution_control_source_authority(
    authority_path: Path = (
        GENERATION2C_EXECUTION_CONTROL_SOURCE_AUTHORITY_PATH
    ),
) -> Generation2CExecutionControlSourceAuthority:
    if not isinstance(authority_path, Path):
        raise TypeError("authority_path must be Path")

    try:
        document = json.loads(authority_path.read_bytes())
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(
            "execution-control source authority manifest is unavailable"
        ) from exc

    if not isinstance(document, dict):
        raise ValueError("authority manifest must be JSON object")

    expected_keys = {
        "authority_identity",
        "authority_namespace",
        "authorized_source_count",
        "authorized_sources",
        "contract_version",
    }
    if set(document) != expected_keys:
        raise ValueError("authority manifest schema mismatch")

    raw_sources = document["authorized_sources"]
    if not isinstance(raw_sources, list):
        raise ValueError("authorized_sources must be list")

    sources = tuple(dict(row) for row in raw_sources)

    authority = Generation2CExecutionControlSourceAuthority(
        contract_version=document["contract_version"],
        authority_namespace=document["authority_namespace"],
        authorized_source_count=document["authorized_source_count"],
        authorized_sources=sources,
        authority_identity=document["authority_identity"],
    )

    expected_identity = _compute_identity(
        contract_version=authority.contract_version,
        authority_namespace=authority.authority_namespace,
        authorized_source_count=authority.authorized_source_count,
        authorized_sources=authority.authorized_sources,
    )

    if authority.authority_identity != expected_identity:
        raise ValueError("authority identity mismatch")

    return authority


def verify_generation2c_execution_control_source_authority(
    *,
    authority: Generation2CExecutionControlSourceAuthority,
    repository_root: Path,
) -> None:
    if type(authority) is not Generation2CExecutionControlSourceAuthority:
        raise TypeError("authority has wrong type")

    if not isinstance(repository_root, Path):
        raise TypeError("repository_root must be Path")

    for row in authority.authorized_sources:
        source_path = repository_root / row["path"]

        try:
            source_bytes = source_path.read_bytes()
        except OSError as exc:
            raise ValueError(
                f"authorized execution-control source unavailable: "
                f"{row['path']}"
            ) from exc

        observed = sha256(source_bytes).hexdigest()

        if observed != row["sha256"]:
            raise ValueError(
                "execution-control source SHA-256 mismatch: "
                f"{row['path']}"
            )
