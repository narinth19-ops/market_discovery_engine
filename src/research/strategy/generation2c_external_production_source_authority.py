"""External immutable source-byte authority for Generation-2C production."""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
from typing import Mapping


GENERATION2C_EXTERNAL_SOURCE_AUTHORITY_PATH = Path(
    "docs/strategy-research/generation-2c/"
    "16-production-source-authority-manifest.json"
)

GENERATION2C_EXTERNAL_SOURCE_AUTHORITY_NAMESPACE = (
    "MDE_GENERATION2C_EXTERNAL_PRODUCTION_SOURCE_AUTHORITY_V1"
)

_SHA256 = re.compile(r"[0-9a-f]{64}")
_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}")

_EXPECTED_PATHS = (
    "src/research/strategy/generation2c_production_invocation.py",
    "src/research/strategy/generation2c_sized_trade_replay_ingress.py",
    "src/research/strategy/generation2c_portfolio_feasibility_runner.py",
    "src/research/strategy/generation2c_portfolio_feasibility_evaluator.py",
    "src/research/strategy/generation2c_portfolio_feasibility_result.py",
    "src/research/strategy/generation2c_portfolio_feasibility_publication.py",
)


@dataclass(frozen=True)
class Generation2CExternalProductionSourceAuthority:
    """Immutable verified external source authority."""

    contract_version: int
    authority_namespace: str
    authorized_source_count: int
    authorized_sources: tuple[dict[str, str], ...]
    authority_identity: str

    def __post_init__(self) -> None:
        if self.contract_version != 1:
            raise ValueError("contract_version must be 1")

        if (
            self.authority_namespace
            != GENERATION2C_EXTERNAL_SOURCE_AUTHORITY_NAMESPACE
        ):
            raise ValueError("authority_namespace mismatch")

        if self.authorized_source_count != 6:
            raise ValueError("authorized_source_count must be 6")

        if len(self.authorized_sources) != 6:
            raise ValueError("authorized_sources must contain exactly six sources")

        if tuple(row["path"] for row in self.authorized_sources) != _EXPECTED_PATHS:
            raise ValueError("authorized source inventory mismatch")

        for row in self.authorized_sources:
            if tuple(row) != ("path", "sha256"):
                raise ValueError("authorized source row schema mismatch")

            if not isinstance(row["path"], str):
                raise TypeError("authorized source path must be str")

            digest = row["sha256"]
            if not isinstance(digest, str) or _SHA256.fullmatch(digest) is None:
                raise ValueError(
                    "authorized source sha256 must be lowercase 64-hex"
                )

        if (
            not isinstance(self.authority_identity, str)
            or _IDENTITY.fullmatch(self.authority_identity) is None
        ):
            raise ValueError("authority_identity must be canonical SHA-256")


def _canonical_identity(
    *,
    contract_version: int,
    authority_namespace: str,
    authorized_source_count: int,
    authorized_sources: tuple[dict[str, str], ...],
) -> str:
    preimage = {
        "contract_version": contract_version,
        "authority_namespace": authority_namespace,
        "authorized_source_count": authorized_source_count,
        "authorized_sources": list(authorized_sources),
    }

    canonical = json.dumps(
        preimage,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

    return "sha256:" + sha256(canonical).hexdigest()


def load_generation2c_external_production_source_authority(
    authority_path: Path = GENERATION2C_EXTERNAL_SOURCE_AUTHORITY_PATH,
) -> Generation2CExternalProductionSourceAuthority:
    """Load and verify the canonical external authority manifest."""

    if not isinstance(authority_path, Path):
        raise TypeError("authority_path must be Path")

    try:
        document = json.loads(authority_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(
            "Generation-2C external source authority unavailable or invalid"
        ) from exc

    if not isinstance(document, Mapping):
        raise ValueError("external source authority must be JSON object")

    if tuple(document) != (
        "contract_version",
        "authority_namespace",
        "authorized_source_count",
        "authorized_sources",
        "authority_identity",
    ):
        raise ValueError("external source authority schema mismatch")

    raw_sources = document["authorized_sources"]
    if not isinstance(raw_sources, list):
        raise ValueError("authorized_sources must be list")

    sources: tuple[dict[str, str], ...] = tuple(
        dict(row) if isinstance(row, Mapping) else {}
        for row in raw_sources
    )

    authority = Generation2CExternalProductionSourceAuthority(
        contract_version=document["contract_version"],
        authority_namespace=document["authority_namespace"],
        authorized_source_count=document["authorized_source_count"],
        authorized_sources=sources,
        authority_identity=document["authority_identity"],
    )

    expected_identity = _canonical_identity(
        contract_version=authority.contract_version,
        authority_namespace=authority.authority_namespace,
        authorized_source_count=authority.authorized_source_count,
        authorized_sources=authority.authorized_sources,
    )

    if authority.authority_identity != expected_identity:
        raise ValueError("external source authority identity mismatch")

    return authority


def verify_generation2c_external_production_source_authority(
    *,
    authority: Generation2CExternalProductionSourceAuthority,
    repository_root: Path,
) -> None:
    """Verify all six authorized production source files as raw bytes."""

    if type(authority) is not Generation2CExternalProductionSourceAuthority:
        raise TypeError(
            "authority must be "
            "Generation2CExternalProductionSourceAuthority"
        )

    if not isinstance(repository_root, Path):
        raise TypeError("repository_root must be Path")

    if authority.authorized_source_count != 6:
        raise ValueError("authorized source count mismatch")

    if len(authority.authorized_sources) != 6:
        raise ValueError("authorized source inventory mismatch")

    for row in authority.authorized_sources:
        relative_path = Path(row["path"])
        source_path = repository_root / relative_path

        try:
            source_bytes = source_path.read_bytes()
        except OSError as exc:
            raise ValueError(
                f"authorized production source unavailable: {relative_path}"
            ) from exc

        observed = sha256(source_bytes).hexdigest()

        if observed != row["sha256"]:
            raise ValueError(
                f"production source SHA-256 mismatch: {relative_path}"
            )


GENERATION2C_EXTERNAL_SOURCE_AUTHORITY_IDENTITY = (
    load_generation2c_external_production_source_authority().authority_identity
)
