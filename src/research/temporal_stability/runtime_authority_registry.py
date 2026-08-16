"""Immutable trust roots for runtime-observation authority issuance."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re

from .source_contract_domain import (
    RuntimeEntryOrdering,
    RuntimeInventorySource,
    RuntimeObservationRole,
)


__all__ = (
    "RuntimeAuthorityIssuerContract",
    "RuntimePackageContractAuthority",
    "get_baseline_rerun_package_contract_authority",
    "get_runtime_authority_issuer_contract",
)


_SHA256 = re.compile(r"sha256:[0-9a-f]{64}\Z")


def _canonical_identity(projection: dict[str, object]) -> str:
    encoded = json.dumps(
        projection,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def _require_identity(value: object, field_name: str) -> str:
    if type(value) is not str or _SHA256.fullmatch(value) is None:
        raise ValueError(f"{field_name} must be a canonical SHA-256 identity")
    return value


def _require_positive_integer(value: object, field_name: str) -> int:
    if type(value) is not int or value < 1:
        raise ValueError(f"{field_name} must be an exact positive integer")
    return value


@dataclass(frozen=True)
class RuntimeAuthorityIssuerContract:
    authority_kind: str
    schema_version: int
    issuer_contract_version: int
    supported_source_ids: tuple[str, ...]
    supported_authority_contract_versions: tuple[int, ...]
    request_projection_version: int
    evidence_projection_version: int
    authority_projection_version: int
    issuer_identity: str

    def __post_init__(self) -> None:
        if self.authority_kind != "MDE_RUNTIME_OBSERVATION_AUTHORITY_ISSUER":
            raise ValueError("runtime authority issuer kind mismatch")
        for field_name in (
            "schema_version",
            "issuer_contract_version",
            "request_projection_version",
            "evidence_projection_version",
            "authority_projection_version",
        ):
            _require_positive_integer(getattr(self, field_name), field_name)
        if type(self.supported_source_ids) is not tuple or self.supported_source_ids != (
            "S08",
            "S09",
            "S21",
        ):
            raise ValueError("runtime issuer source inventory mismatch")
        if (
            type(self.supported_authority_contract_versions) is not tuple
            or self.supported_authority_contract_versions != (1,)
        ):
            raise ValueError("runtime issuer authority-version inventory mismatch")
        observed = _require_identity(self.issuer_identity, "issuer_identity")
        projection = {
            "authority_kind": self.authority_kind,
            "authority_projection_version": self.authority_projection_version,
            "evidence_projection_version": self.evidence_projection_version,
            "issuer_contract_version": self.issuer_contract_version,
            "request_projection_version": self.request_projection_version,
            "schema_version": self.schema_version,
            "supported_authority_contract_versions": list(
                self.supported_authority_contract_versions
            ),
            "supported_source_ids": list(self.supported_source_ids),
        }
        if observed != _canonical_identity(projection):
            raise ValueError("issuer_identity mismatch")


@dataclass(frozen=True)
class RuntimePackageContractAuthority:
    authority_kind: str
    contract_version: int
    source_ids: tuple[str, ...]
    roles: tuple[RuntimeObservationRole, ...]
    inventory_source: RuntimeInventorySource
    entry_ordering: RuntimeEntryOrdering
    package_contract_identity: str

    def __post_init__(self) -> None:
        if self.authority_kind != "MDE_BASELINE_RERUN_RUNTIME_PACKAGE_CONTRACT":
            raise ValueError("runtime package authority kind mismatch")
        _require_positive_integer(self.contract_version, "contract_version")
        if self.source_ids != ("S08", "S09"):
            raise ValueError("runtime package source binding mismatch")
        if self.roles != (
            RuntimeObservationRole.BASELINE,
            RuntimeObservationRole.INDEPENDENT_RERUN,
        ):
            raise ValueError("runtime package role binding mismatch")
        if self.inventory_source is not RuntimeInventorySource.AUTHORITY_QUALIFIED_INVOCATION:
            raise ValueError("runtime package inventory authority mismatch")
        if self.entry_ordering is not RuntimeEntryOrdering.UTF8_RELATIVE_PATH:
            raise ValueError("runtime package ordering mismatch")
        observed = _require_identity(
            self.package_contract_identity,
            "package_contract_identity",
        )
        projection = {
            "authority_kind": self.authority_kind,
            "contract_version": self.contract_version,
            "entry_ordering": self.entry_ordering.value,
            "inventory_source": self.inventory_source.value,
            "roles": [role.value for role in self.roles],
            "source_ids": list(self.source_ids),
        }
        if observed != _canonical_identity(projection):
            raise ValueError("package_contract_identity mismatch")


_ISSUER_PROJECTION = {
    "authority_kind": "MDE_RUNTIME_OBSERVATION_AUTHORITY_ISSUER",
    "authority_projection_version": 1,
    "evidence_projection_version": 1,
    "issuer_contract_version": 1,
    "request_projection_version": 1,
    "schema_version": 1,
    "supported_authority_contract_versions": [1],
    "supported_source_ids": ["S08", "S09", "S21"],
}

_RUNTIME_AUTHORITY_ISSUER = RuntimeAuthorityIssuerContract(
    authority_kind="MDE_RUNTIME_OBSERVATION_AUTHORITY_ISSUER",
    schema_version=1,
    issuer_contract_version=1,
    supported_source_ids=("S08", "S09", "S21"),
    supported_authority_contract_versions=(1,),
    request_projection_version=1,
    evidence_projection_version=1,
    authority_projection_version=1,
    issuer_identity=_canonical_identity(_ISSUER_PROJECTION),
)

_PACKAGE_PROJECTION = {
    "authority_kind": "MDE_BASELINE_RERUN_RUNTIME_PACKAGE_CONTRACT",
    "contract_version": 1,
    "entry_ordering": RuntimeEntryOrdering.UTF8_RELATIVE_PATH.value,
    "inventory_source": RuntimeInventorySource.AUTHORITY_QUALIFIED_INVOCATION.value,
    "roles": [
        RuntimeObservationRole.BASELINE.value,
        RuntimeObservationRole.INDEPENDENT_RERUN.value,
    ],
    "source_ids": ["S08", "S09"],
}

_BASELINE_RERUN_PACKAGE_AUTHORITY = RuntimePackageContractAuthority(
    authority_kind="MDE_BASELINE_RERUN_RUNTIME_PACKAGE_CONTRACT",
    contract_version=1,
    source_ids=("S08", "S09"),
    roles=(
        RuntimeObservationRole.BASELINE,
        RuntimeObservationRole.INDEPENDENT_RERUN,
    ),
    inventory_source=RuntimeInventorySource.AUTHORITY_QUALIFIED_INVOCATION,
    entry_ordering=RuntimeEntryOrdering.UTF8_RELATIVE_PATH,
    package_contract_identity=_canonical_identity(_PACKAGE_PROJECTION),
)


def get_runtime_authority_issuer_contract() -> RuntimeAuthorityIssuerContract:
    return _RUNTIME_AUTHORITY_ISSUER


def get_baseline_rerun_package_contract_authority(
) -> RuntimePackageContractAuthority:
    return _BASELINE_RERUN_PACKAGE_AUTHORITY
