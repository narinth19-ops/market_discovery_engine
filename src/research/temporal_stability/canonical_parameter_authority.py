"""Canonical owner authority for reconciliation invocation parameters."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re


__all__ = (
    "CanonicalParameterBinding",
    "CanonicalParameterAuthority",
    "build_canonical_parameter_authority",
)


_AUTHORITY_KIND = "MDE_RECONCILIATION_CANONICAL_PARAMETER_BINDINGS"
_SOURCE_LEDGER_AUTHORITY_IDENTITY = (
    "sha256:c9888bc8fd323e104cd5672d83ffe6c03231f5e00c20160b07bb6d8b9c95fd48"
)
_PRIMITIVE_CONTRACT_AUTHORITY_IDENTITY = (
    "sha256:7e0be3b0089629ff0b55678ea89f6da61f365eefbd7ca73cafb448a5f3ddddf2"
)
_SEMANTIC_INTENT = "RENDER_INTEGRITY_EVIDENCE_GATE"
_REQUIRED_DECISION_BASIS = (
    "METHODOLOGY_RENDER_EQUIVALENCE_REQUIRED",
    "EXECUTIVE_RENDER_EQUIVALENCE_REQUIRED",
    "BOTH_CHECKS_REQUIRED_FOR_RECONCILIATION_SUCCESS",
)
_PROHIBITED_DECISION_BASIS = frozenset(
    {
        "COPIED_FROM_HISTORICAL_PRIMITIVE_REGISTRY",
        "INFERRED_FROM_INPUT_CARDINALITY",
        "DEFAULT_MINIMUM_INPUTS",
        "COERCED_FROM_STRING",
        "NORMALIZED_PARAMETER_VALUE",
    }
)
_IDENTITY_PATTERN = re.compile(r"sha256:[0-9a-f]{64}\Z")


def _canonical_bytes(value: object) -> bytes:
    return json.dumps(
        value,
        sort_keys=True,
        allow_nan=False,
        separators=(",", ":"),
    ).encode("utf-8")


def _projection_identity(value: object) -> str:
    return "sha256:" + hashlib.sha256(_canonical_bytes(value)).hexdigest()


def _exact_string(value: object, name: str) -> str:
    if type(value) is not str:
        raise TypeError(f"{name} must be an exact str")
    if not value:
        raise ValueError(f"{name} must not be empty")
    return value


def _exact_positive_int(value: object, name: str) -> int:
    if type(value) is not int:
        raise TypeError(f"{name} must be an exact int")
    if value < 1:
        raise ValueError(f"{name} must be positive")
    return value


def _identity(value: object, name: str) -> str:
    value = _exact_string(value, name)
    if _IDENTITY_PATTERN.fullmatch(value) is None:
        raise ValueError(f"{name} must be a lowercase SHA-256 identity")
    return value


def _binding_projection(binding: "CanonicalParameterBinding") -> dict[str, object]:
    return {
        "authority_version": binding.authority_version,
        "canonical_value": binding.canonical_value,
        "decision_basis": list(binding.decision_basis),
        "declared_value_type": binding.declared_value_type,
        "node_id": binding.node_id,
        "parameter_name": binding.parameter_name,
        "primitive_contract_authority_identity": (
            binding.primitive_contract_authority_identity
        ),
        "primitive_contract_version": binding.primitive_contract_version,
        "primitive_id": binding.primitive_id,
        "reconciliation_id": binding.reconciliation_id,
        "semantic_intent": binding.semantic_intent,
        "source_ledger_authority_identity": binding.source_ledger_authority_identity,
    }


@dataclass(frozen=True)
class CanonicalParameterBinding:
    reconciliation_id: str
    node_id: str
    primitive_id: str
    parameter_name: str
    canonical_value: int
    declared_value_type: str
    primitive_contract_authority_identity: str
    primitive_contract_version: int
    source_ledger_authority_identity: str
    authority_version: int
    semantic_intent: str
    decision_basis: tuple[str, ...]
    binding_identity: str

    def __post_init__(self) -> None:
        exact_values = {
            "reconciliation_id": "RECON_038",
            "node_id": "n08_boolean_all",
            "primitive_id": "BOOLEAN_ALL",
            "parameter_name": "minimum_inputs",
            "declared_value_type": "INTEGER",
            "semantic_intent": _SEMANTIC_INTENT,
        }
        for name, expected in exact_values.items():
            actual = _exact_string(getattr(self, name), name)
            if actual != expected:
                raise ValueError(f"{name} does not match the owner decision")

        if type(self.canonical_value) is not int:
            raise TypeError("canonical_value must be an exact int")
        if self.canonical_value != 2:
            raise ValueError("canonical_value must equal the owner-approved value 2")

        _exact_positive_int(self.primitive_contract_version, "primitive_contract_version")
        _exact_positive_int(self.authority_version, "authority_version")
        if self.primitive_contract_version != 1 or self.authority_version != 1:
            raise ValueError("only authority version 1 is supported")

        contract_identity = _identity(
            self.primitive_contract_authority_identity,
            "primitive_contract_authority_identity",
        )
        ledger_identity = _identity(
            self.source_ledger_authority_identity,
            "source_ledger_authority_identity",
        )
        if contract_identity != _PRIMITIVE_CONTRACT_AUTHORITY_IDENTITY:
            raise ValueError("primitive contract authority identity mismatch")
        if ledger_identity != _SOURCE_LEDGER_AUTHORITY_IDENTITY:
            raise ValueError("source ledger authority identity mismatch")

        if type(self.decision_basis) is not tuple:
            raise TypeError("decision_basis must be an exact tuple")
        if not self.decision_basis:
            raise ValueError("decision_basis must not be empty")
        for item in self.decision_basis:
            _exact_string(item, "decision_basis item")
        if self.decision_basis[: len(_REQUIRED_DECISION_BASIS)] != _REQUIRED_DECISION_BASIS:
            raise ValueError("decision_basis must record all mandatory render checks")
        if _PROHIBITED_DECISION_BASIS.intersection(self.decision_basis):
            raise ValueError("decision_basis contains a prohibited justification")

        identity = _identity(self.binding_identity, "binding_identity")
        if identity != _projection_identity(_binding_projection(self)):
            raise ValueError("binding_identity mismatch")


def _authority_projection(
    authority_kind: str,
    schema_version: int,
    authority_version: int,
    source_ledger_authority_identity: str,
    primitive_contract_authority_identity: str,
    bindings: tuple[CanonicalParameterBinding, ...],
) -> dict[str, object]:
    return {
        "authority_kind": authority_kind,
        "authority_version": authority_version,
        "bindings": [binding.binding_identity for binding in bindings],
        "primitive_contract_authority_identity": primitive_contract_authority_identity,
        "schema_version": schema_version,
        "source_ledger_authority_identity": source_ledger_authority_identity,
    }


@dataclass(frozen=True)
class CanonicalParameterAuthority:
    authority_kind: str
    schema_version: int
    authority_version: int
    source_ledger_authority_identity: str
    primitive_contract_authority_identity: str
    bindings: tuple[CanonicalParameterBinding, ...]
    authority_identity: str

    def __post_init__(self) -> None:
        if _exact_string(self.authority_kind, "authority_kind") != _AUTHORITY_KIND:
            raise ValueError("authority_kind mismatch")
        _exact_positive_int(self.schema_version, "schema_version")
        _exact_positive_int(self.authority_version, "authority_version")
        if self.schema_version != 1 or self.authority_version != 1:
            raise ValueError("only schema and authority version 1 are supported")
        if type(self.bindings) is not tuple:
            raise TypeError("bindings must be an exact tuple")
        if len(self.bindings) != 1:
            raise ValueError("authority must contain exactly one binding")
        if type(self.bindings[0]) is not CanonicalParameterBinding:
            raise TypeError("bindings must contain exact CanonicalParameterBinding values")

        ledger_identity = _identity(
            self.source_ledger_authority_identity,
            "source_ledger_authority_identity",
        )
        contract_identity = _identity(
            self.primitive_contract_authority_identity,
            "primitive_contract_authority_identity",
        )
        if ledger_identity != _SOURCE_LEDGER_AUTHORITY_IDENTITY:
            raise ValueError("source ledger authority identity mismatch")
        if contract_identity != _PRIMITIVE_CONTRACT_AUTHORITY_IDENTITY:
            raise ValueError("primitive contract authority identity mismatch")
        binding = self.bindings[0]
        if binding.source_ledger_authority_identity != ledger_identity:
            raise ValueError("binding source authority mismatch")
        if binding.primitive_contract_authority_identity != contract_identity:
            raise ValueError("binding contract authority mismatch")
        if binding.authority_version != self.authority_version:
            raise ValueError("binding authority version mismatch")

        identity = _identity(self.authority_identity, "authority_identity")
        expected = _projection_identity(
            _authority_projection(
                self.authority_kind,
                self.schema_version,
                self.authority_version,
                ledger_identity,
                contract_identity,
                self.bindings,
            )
        )
        if identity != expected:
            raise ValueError("authority_identity mismatch")


def build_canonical_parameter_authority(
    *,
    canonical_value: int,
    semantic_intent: str,
    decision_basis: tuple[str, ...],
    source_ledger_authority_identity: str,
    primitive_contract_authority_identity: str,
) -> CanonicalParameterAuthority:
    """Build the single explicit owner-approved invocation parameter authority."""

    projection = {
        "authority_version": 1,
        "canonical_value": canonical_value,
        "decision_basis": list(decision_basis) if type(decision_basis) is tuple else decision_basis,
        "declared_value_type": "INTEGER",
        "node_id": "n08_boolean_all",
        "parameter_name": "minimum_inputs",
        "primitive_contract_authority_identity": primitive_contract_authority_identity,
        "primitive_contract_version": 1,
        "primitive_id": "BOOLEAN_ALL",
        "reconciliation_id": "RECON_038",
        "semantic_intent": semantic_intent,
        "source_ledger_authority_identity": source_ledger_authority_identity,
    }
    binding = CanonicalParameterBinding(
        reconciliation_id="RECON_038",
        node_id="n08_boolean_all",
        primitive_id="BOOLEAN_ALL",
        parameter_name="minimum_inputs",
        canonical_value=canonical_value,
        declared_value_type="INTEGER",
        primitive_contract_authority_identity=primitive_contract_authority_identity,
        primitive_contract_version=1,
        source_ledger_authority_identity=source_ledger_authority_identity,
        authority_version=1,
        semantic_intent=semantic_intent,
        decision_basis=decision_basis,
        binding_identity=_projection_identity(projection),
    )
    bindings = (binding,)
    authority_projection = _authority_projection(
        _AUTHORITY_KIND,
        1,
        1,
        source_ledger_authority_identity,
        primitive_contract_authority_identity,
        bindings,
    )
    return CanonicalParameterAuthority(
        authority_kind=_AUTHORITY_KIND,
        schema_version=1,
        authority_version=1,
        source_ledger_authority_identity=source_ledger_authority_identity,
        primitive_contract_authority_identity=primitive_contract_authority_identity,
        bindings=bindings,
        authority_identity=_projection_identity(authority_projection),
    )
