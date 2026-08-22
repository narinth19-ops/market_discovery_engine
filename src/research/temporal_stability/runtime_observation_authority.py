"""Issued runtime-observation authority boundary."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re
from types import SimpleNamespace

from .runtime_authority_registry import (
    get_baseline_rerun_package_contract_authority,
    get_runtime_authority_issuer_contract,
)
from .runtime_observations import (
    RuntimeObservationAuthority,
    _runtime_authority_identity,
)
from .source_contract_domain import (
    RuntimeEntryOrdering,
    RuntimeInventorySource,
)
from .source_contract_registry import (
    get_future_package_contract_authority,
    get_source_contract,
)


__all__ = (
    "RuntimeAuthorityEvidence",
    "RuntimeAuthorityRequest",
    "build_runtime_authority_request",
    "build_runtime_observation_authority",
    "issue_runtime_authority",
    "verify_runtime_authority_evidence",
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


def _request_projection(
    *,
    source_id: str,
    execution_identity: str,
    scientific_run_identity: str,
    implementation_identity: str,
    package_instance_identity: str,
    generation_provenance_identity: str,
    frozen_input_identities: tuple[str, ...],
    operational_root_fingerprint: str,
    requested_inventory: tuple[str, ...],
) -> dict[str, object]:
    return {
        "execution_identity": execution_identity,
        "frozen_input_identities": list(frozen_input_identities),
        "generation_provenance_identity": generation_provenance_identity,
        "implementation_identity": implementation_identity,
        "operational_root_fingerprint": operational_root_fingerprint,
        "package_instance_identity": package_instance_identity,
        "requested_inventory": list(requested_inventory),
        "scientific_run_identity": scientific_run_identity,
        "source_id": source_id,
    }


@dataclass(frozen=True)
class RuntimeAuthorityRequest:
    source_id: str
    execution_identity: str
    scientific_run_identity: str
    implementation_identity: str
    package_instance_identity: str
    generation_provenance_identity: str
    frozen_input_identities: tuple[str, ...]
    operational_root_fingerprint: str
    requested_inventory: tuple[str, ...]
    request_identity: str

    def __post_init__(self) -> None:
        if type(self.source_id) is not str or not self.source_id:
            raise ValueError("source_id must be a nonempty exact string")
        for field_name in (
            "execution_identity",
            "scientific_run_identity",
            "implementation_identity",
            "package_instance_identity",
            "generation_provenance_identity",
            "request_identity",
        ):
            _require_identity(getattr(self, field_name), field_name)
        if type(self.frozen_input_identities) is not tuple or not self.frozen_input_identities:
            raise ValueError("frozen_input_identities must be a nonempty exact tuple")
        for value in self.frozen_input_identities:
            _require_identity(value, "frozen_input_identities item")
        if len(set(self.frozen_input_identities)) != len(self.frozen_input_identities):
            raise ValueError("frozen_input_identities must be unique")
        if self.frozen_input_identities != tuple(sorted(self.frozen_input_identities)):
            raise ValueError("frozen_input_identities must be ordered")
        if (
            type(self.operational_root_fingerprint) is not str
            or not self.operational_root_fingerprint
        ):
            raise ValueError("operational_root_fingerprint must be nonempty")
        if type(self.requested_inventory) is not tuple or not self.requested_inventory:
            raise ValueError("requested_inventory must be a nonempty exact tuple")
        if any(type(path) is not str or not path for path in self.requested_inventory):
            raise ValueError("requested_inventory must contain nonempty exact strings")
        expected = _canonical_identity(
            _request_projection(
                source_id=self.source_id,
                execution_identity=self.execution_identity,
                scientific_run_identity=self.scientific_run_identity,
                implementation_identity=self.implementation_identity,
                package_instance_identity=self.package_instance_identity,
                generation_provenance_identity=self.generation_provenance_identity,
                frozen_input_identities=self.frozen_input_identities,
                operational_root_fingerprint=self.operational_root_fingerprint,
                requested_inventory=self.requested_inventory,
            )
        )
        if self.request_identity != expected:
            raise ValueError("request_identity mismatch")


@dataclass(frozen=True)
class RuntimeAuthorityEvidence:
    issuer_identity: str
    issuer_contract_version: int
    source_id: str
    request_identity: str
    issued_payload_identity: str
    authority_contract_version: int
    runtime_contract_version: int
    package_contract_identity: str
    package_contract_version: int
    inventory_authority_identity: str
    evidence_identity: str

    def __post_init__(self) -> None:
        for field_name in (
            "issuer_identity",
            "request_identity",
            "issued_payload_identity",
            "package_contract_identity",
            "inventory_authority_identity",
            "evidence_identity",
        ):
            _require_identity(getattr(self, field_name), field_name)
        for field_name in (
            "issuer_contract_version",
            "authority_contract_version",
            "runtime_contract_version",
            "package_contract_version",
        ):
            value = getattr(self, field_name)
            if type(value) is not int or value < 1:
                raise ValueError(f"{field_name} must be an exact positive integer")
        if type(self.source_id) is not str or not self.source_id:
            raise ValueError("source_id must be a nonempty exact string")


def build_runtime_authority_request(
    *,
    source_id: str,
    execution_identity: str,
    scientific_run_identity: str,
    implementation_identity: str,
    package_instance_identity: str,
    generation_provenance_identity: str,
    frozen_input_identities: tuple[str, ...],
    operational_root_fingerprint: str,
    requested_inventory: tuple[str, ...],
) -> RuntimeAuthorityRequest:
    projection = _request_projection(
        source_id=source_id,
        execution_identity=execution_identity,
        scientific_run_identity=scientific_run_identity,
        implementation_identity=implementation_identity,
        package_instance_identity=package_instance_identity,
        generation_provenance_identity=generation_provenance_identity,
        frozen_input_identities=frozen_input_identities,
        operational_root_fingerprint=operational_root_fingerprint,
        requested_inventory=requested_inventory,
    )
    return RuntimeAuthorityRequest(
        source_id=source_id,
        execution_identity=execution_identity,
        scientific_run_identity=scientific_run_identity,
        implementation_identity=implementation_identity,
        package_instance_identity=package_instance_identity,
        generation_provenance_identity=generation_provenance_identity,
        frozen_input_identities=frozen_input_identities,
        operational_root_fingerprint=operational_root_fingerprint,
        requested_inventory=requested_inventory,
        request_identity=_canonical_identity(projection),
    )


def _resolve_bindings(request: RuntimeAuthorityRequest) -> tuple[object, object, tuple[str, ...]]:
    try:
        source = get_source_contract(request.source_id)
        runtime_contract = source.runtime_observation_contract
    except (KeyError, AttributeError) as error:
        raise ValueError("runtime source contract is unavailable") from error
    if runtime_contract is None:
        raise ValueError("source does not own a runtime observation contract")
    issuer = get_runtime_authority_issuer_contract()
    if request.source_id not in issuer.supported_source_ids:
        raise ValueError("runtime source is not supported by issuer")
    if request.source_id in {"S08", "S09"}:
        package = get_baseline_rerun_package_contract_authority()
        if request.source_id not in package.source_ids:
            raise ValueError("baseline/rerun package authority mismatch")
        expected_inventory = request.requested_inventory
        if expected_inventory != tuple(
            sorted(expected_inventory, key=lambda path: path.encode("utf-8"))
        ):
            raise ValueError("requested inventory ordering mismatch")
    elif request.source_id == "S21":
        package = get_future_package_contract_authority()
        expected_inventory = package.declared_inventory
        if request.requested_inventory != expected_inventory:
            raise ValueError("future package inventory mismatch")
    else:
        raise ValueError("runtime source is not supported by issuer")
    return issuer, package, expected_inventory


def _evidence_projection(evidence: RuntimeAuthorityEvidence) -> dict[str, object]:
    return {
        "authority_contract_version": evidence.authority_contract_version,
        "inventory_authority_identity": evidence.inventory_authority_identity,
        "issued_payload_identity": evidence.issued_payload_identity,
        "issuer_contract_version": evidence.issuer_contract_version,
        "issuer_identity": evidence.issuer_identity,
        "package_contract_identity": evidence.package_contract_identity,
        "package_contract_version": evidence.package_contract_version,
        "request_identity": evidence.request_identity,
        "runtime_contract_version": evidence.runtime_contract_version,
        "source_id": evidence.source_id,
    }


def issue_runtime_authority(
    request: RuntimeAuthorityRequest,
) -> RuntimeAuthorityEvidence:
    if type(request) is not RuntimeAuthorityRequest:
        raise TypeError("request must be an exact RuntimeAuthorityRequest")
    request.__post_init__()
    issuer, package, expected_inventory = _resolve_bindings(request)
    runtime_contract = get_source_contract(request.source_id).runtime_observation_contract
    assert runtime_contract is not None
    requirement = runtime_contract.authority_requirement
    package_identity = getattr(package, "package_contract_identity", None)
    if package_identity is None:
        package_identity = package.contract_identity
    package_version = getattr(package, "contract_version")
    inventory_identity = _canonical_identity(
        {
            "entry_ordering": runtime_contract.ordering.value,
            "expected_inventory": list(expected_inventory),
            "source_id": request.source_id,
        }
    )
    payload_identity = _canonical_identity(
        {
            "authority_contract_version": requirement.authority_contract_version,
            "entry_ordering": runtime_contract.ordering.value,
            "inventory_authority_identity": inventory_identity,
            "package_contract_identity": package_identity,
            "package_contract_version": package_version,
            "request_identity": request.request_identity,
            "runtime_contract_version": runtime_contract.runtime_contract_version,
        }
    )
    provisional = RuntimeAuthorityEvidence(
        issuer_identity=issuer.issuer_identity,
        issuer_contract_version=issuer.issuer_contract_version,
        source_id=request.source_id,
        request_identity=request.request_identity,
        issued_payload_identity=payload_identity,
        authority_contract_version=requirement.authority_contract_version,
        runtime_contract_version=runtime_contract.runtime_contract_version,
        package_contract_identity=package_identity,
        package_contract_version=package_version,
        inventory_authority_identity=inventory_identity,
        evidence_identity=_identity_placeholder(),
    )
    return replace_evidence_identity(
        provisional,
        _canonical_identity(_evidence_projection(provisional)),
    )


def _identity_placeholder() -> str:
    return "sha256:" + ("0" * 64)


def replace_evidence_identity(
    evidence: RuntimeAuthorityEvidence,
    identity: str,
) -> RuntimeAuthorityEvidence:
    return RuntimeAuthorityEvidence(
        issuer_identity=evidence.issuer_identity,
        issuer_contract_version=evidence.issuer_contract_version,
        source_id=evidence.source_id,
        request_identity=evidence.request_identity,
        issued_payload_identity=evidence.issued_payload_identity,
        authority_contract_version=evidence.authority_contract_version,
        runtime_contract_version=evidence.runtime_contract_version,
        package_contract_identity=evidence.package_contract_identity,
        package_contract_version=evidence.package_contract_version,
        inventory_authority_identity=evidence.inventory_authority_identity,
        evidence_identity=identity,
    )


def verify_runtime_authority_evidence(
    request: RuntimeAuthorityRequest,
    evidence: RuntimeAuthorityEvidence,
) -> RuntimeObservationAuthority:
    if type(request) is not RuntimeAuthorityRequest:
        raise TypeError("request must be an exact RuntimeAuthorityRequest")
    if type(evidence) is not RuntimeAuthorityEvidence:
        raise TypeError("evidence must be an exact RuntimeAuthorityEvidence")
    expected = issue_runtime_authority(request)
    if evidence != expected:
        raise ValueError("runtime authority evidence mismatch")
    _, _, expected_inventory = _resolve_bindings(request)
    runtime_contract = get_source_contract(request.source_id).runtime_observation_contract
    assert runtime_contract is not None
    values = {
        "authority_contract_version": evidence.authority_contract_version,
        "source_id": request.source_id,
        "issuer_identity": evidence.issuer_identity,
        "issuer_contract_version": evidence.issuer_contract_version,
        "issuer_evidence_identity": evidence.evidence_identity,
        "issued_payload_identity": evidence.issued_payload_identity,
        "execution_identity": request.execution_identity,
        "scientific_run_identity": request.scientific_run_identity,
        "implementation_identity": request.implementation_identity,
        "package_instance_identity": request.package_instance_identity,
        "generation_provenance_identity": request.generation_provenance_identity,
        "frozen_input_identities": request.frozen_input_identities,
        "operational_root_fingerprint": request.operational_root_fingerprint,
        "package_contract_identity": evidence.package_contract_identity,
        "package_contract_version": evidence.package_contract_version,
        "expected_inventory": expected_inventory,
        "entry_ordering": runtime_contract.ordering,
        "authenticated": True,
    }
    identity = _runtime_authority_identity(SimpleNamespace(**values))
    return RuntimeObservationAuthority(**values, authority_identity=identity)


def build_runtime_observation_authority(
    request: RuntimeAuthorityRequest,
) -> RuntimeObservationAuthority:
    evidence = issue_runtime_authority(request)
    return verify_runtime_authority_evidence(request, evidence)
