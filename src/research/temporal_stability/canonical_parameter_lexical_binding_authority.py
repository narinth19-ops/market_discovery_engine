"""Canonical lexical transitions for reconciliation primitive parameters.

This boundary records exact, owner-authorized transitions from R5 UTF-8
tokens to closed PrimitiveContract literals.  It deliberately provides no
normalization, alias inference, fallback, or runtime interpretation.
"""

from __future__ import annotations

from dataclasses import dataclass, fields
import hashlib
import json
import re
from typing import Any

from .primitive_contract_domain import PrimitiveId


__all__ = (
    "CanonicalParameterLexicalBinding",
    "CanonicalParameterLexicalAuthority",
    "build_canonical_parameter_lexical_authority",
)


_AUTHORITY_KIND = "MDE_RECONCILIATION_CANONICAL_PARAMETER_LEXICAL_BINDINGS"
_SOURCE_LEDGER_IDENTITY = (
    "sha256:78f882ef0ba96db5a81dd55f4dab6d05ffb545dc4ab269faa04beb99af9f0fd4"
)
_PRIMITIVE_CONTRACT_IDENTITY = (
    "sha256:7e0be3b0089629ff0b55678ea89f6da61f365eefbd7ca73cafb448a5f3ddddf2"
)
_EXISTING_OWNER_IDENTITY = (
    "sha256:bd401765dc579ca3332a8103fcbe610df1360953b94290ded72a3e779406d144"
)
_SEMANTIC_OWNER_IDENTITY = (
    "sha256:1898a9471d79765209f2998fc1a9b6469726123c2ad71c86ebe99828b595e439"
)
_SEMANTIC_OWNER_VERIFICATION_IDENTITY = (
    "sha256:cbee2319bb6e5b74ac2c0f04537a1b3daf51d4c5b2d0238cb1809aad404a46f7"
)
_SHA256_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")


def _canonical_json(value: object) -> bytes:
    return json.dumps(
        value,
        sort_keys=True,
        allow_nan=False,
        separators=(",", ":"),
    ).encode("utf-8")


def _identity(value: object) -> str:
    return "sha256:" + hashlib.sha256(_canonical_json(value)).hexdigest()


def _require_exact_str(name: str, value: object) -> str:
    if type(value) is not str:
        raise TypeError(f"{name} must be an exact str")
    if not value:
        raise ValueError(f"{name} must not be empty")
    return value


def _require_exact_int(name: str, value: object, *, positive: bool = False) -> int:
    if type(value) is not int:
        raise TypeError(f"{name} must be an exact int")
    if positive and value <= 0:
        raise ValueError(f"{name} must be positive")
    if not positive and value < 0:
        raise ValueError(f"{name} must be nonnegative")
    return value


def _require_identity(name: str, value: object) -> str:
    identity = _require_exact_str(name, value)
    if _SHA256_IDENTITY.fullmatch(identity) is None:
        raise ValueError(f"{name} must be an exact lowercase SHA-256 identity")
    return identity


def _binding_projection(binding: "CanonicalParameterLexicalBinding") -> dict[str, Any]:
    return {
        "primitive_id": binding.primitive_id.value,
        "parameter_name": binding.parameter_name,
        "source_value": binding.source_value,
        "source_value_kind": binding.source_value_kind,
        "target_contract_literal": binding.target_contract_literal,
        "source_authority_identity": binding.source_authority_identity,
        "target_contract_authority_identity": (
            binding.target_contract_authority_identity
        ),
        "target_contract_version": binding.target_contract_version,
        "semantic_owner_authority_identity": (
            binding.semantic_owner_authority_identity
        ),
        "semantic_owner_reference_kind": binding.semantic_owner_reference_kind,
        "semantic_owner_reference_value": binding.semantic_owner_reference_value,
        "disposition": binding.disposition,
        "affected_node_identities": [
            [reconciliation_id, node_id]
            for reconciliation_id, node_id in binding.affected_node_identities
        ],
        "affected_occurrence_count": binding.affected_occurrence_count,
    }


@dataclass(frozen=True)
class CanonicalParameterLexicalBinding:
    primitive_id: PrimitiveId
    parameter_name: str
    source_value: str
    source_value_kind: str
    target_contract_literal: str
    source_authority_identity: str
    target_contract_authority_identity: str
    target_contract_version: int
    semantic_owner_authority_identity: str
    semantic_owner_reference_kind: str
    semantic_owner_reference_value: str
    disposition: str
    affected_node_identities: tuple[tuple[str, str], ...]
    affected_occurrence_count: int
    binding_identity: str

    def __post_init__(self) -> None:
        if type(self.primitive_id) is not PrimitiveId:
            raise TypeError("primitive_id must be an exact PrimitiveId")
        _require_exact_str("parameter_name", self.parameter_name)
        _require_exact_str("source_value", self.source_value)
        if self.source_value_kind != "UTF8_STRING":
            raise ValueError("source_value_kind must be UTF8_STRING")
        _require_exact_str("target_contract_literal", self.target_contract_literal)
        _require_identity("source_authority_identity", self.source_authority_identity)
        _require_identity(
            "target_contract_authority_identity",
            self.target_contract_authority_identity,
        )
        _require_exact_int(
            "target_contract_version",
            self.target_contract_version,
            positive=True,
        )
        _require_identity(
            "semantic_owner_authority_identity",
            self.semantic_owner_authority_identity,
        )
        _require_exact_str(
            "semantic_owner_reference_kind",
            self.semantic_owner_reference_kind,
        )
        _require_exact_str(
            "semantic_owner_reference_value",
            self.semantic_owner_reference_value,
        )
        if self.disposition not in {
            "EXISTING_OWNER_MAPPING",
            "NEW_OWNER_ALIAS_DECISION",
        }:
            raise ValueError("unsupported lexical binding disposition")
        if type(self.affected_node_identities) is not tuple:
            raise TypeError("affected_node_identities must be an exact tuple")
        if not self.affected_node_identities:
            raise ValueError("affected_node_identities must not be empty")
        for node in self.affected_node_identities:
            if type(node) is not tuple or len(node) != 2:
                raise TypeError("each affected node identity must be an exact pair")
            _require_exact_str("reconciliation_id", node[0])
            _require_exact_str("node_id", node[1])
        _require_exact_int(
            "affected_occurrence_count",
            self.affected_occurrence_count,
            positive=True,
        )
        if self.affected_occurrence_count != len(self.affected_node_identities):
            raise ValueError("affected occurrence count does not match node inventory")
        _require_identity("binding_identity", self.binding_identity)
        if self.binding_identity != _identity(_binding_projection(self)):
            raise ValueError("binding identity mismatch")


def _authority_projection(
    authority: "CanonicalParameterLexicalAuthority",
) -> dict[str, Any]:
    return {
        "authority_kind": authority.authority_kind,
        "schema_version": authority.schema_version,
        "authority_version": authority.authority_version,
        "source_ledger_authority_identity": (
            authority.source_ledger_authority_identity
        ),
        "primitive_contract_authority_identity": (
            authority.primitive_contract_authority_identity
        ),
        "primitive_contract_version": authority.primitive_contract_version,
        "existing_owner_authority_identity": (
            authority.existing_owner_authority_identity
        ),
        "semantic_owner_authority_identity": (
            authority.semantic_owner_authority_identity
        ),
        "semantic_owner_verification_identity": (
            authority.semantic_owner_verification_identity
        ),
        "pattern_count": authority.pattern_count,
        "occurrence_count": authority.occurrence_count,
        "existing_owner_pattern_count": authority.existing_owner_pattern_count,
        "existing_owner_occurrence_count": (
            authority.existing_owner_occurrence_count
        ),
        "new_owner_pattern_count": authority.new_owner_pattern_count,
        "new_owner_occurrence_count": authority.new_owner_occurrence_count,
        "bindings": [
            {**_binding_projection(binding), "binding_identity": binding.binding_identity}
            for binding in authority.bindings
        ],
    }


@dataclass(frozen=True)
class CanonicalParameterLexicalAuthority:
    authority_kind: str
    schema_version: int
    authority_version: int
    source_ledger_authority_identity: str
    primitive_contract_authority_identity: str
    primitive_contract_version: int
    existing_owner_authority_identity: str
    semantic_owner_authority_identity: str
    semantic_owner_verification_identity: str
    pattern_count: int
    occurrence_count: int
    existing_owner_pattern_count: int
    existing_owner_occurrence_count: int
    new_owner_pattern_count: int
    new_owner_occurrence_count: int
    bindings: tuple[CanonicalParameterLexicalBinding, ...]
    authority_identity: str

    def __post_init__(self) -> None:
        if self.authority_kind != _AUTHORITY_KIND:
            raise ValueError("authority kind mismatch")
        for name in ("schema_version", "authority_version"):
            value = getattr(self, name)
            _require_exact_int(name, value, positive=True)
            if value != 1:
                raise ValueError(f"{name} mismatch")
        if self.source_ledger_authority_identity != _SOURCE_LEDGER_IDENTITY:
            raise ValueError("source ledger authority mismatch")
        if self.primitive_contract_authority_identity != _PRIMITIVE_CONTRACT_IDENTITY:
            raise ValueError("primitive contract authority mismatch")
        if self.primitive_contract_version != 1:
            raise ValueError("primitive contract version mismatch")
        if self.existing_owner_authority_identity != _EXISTING_OWNER_IDENTITY:
            raise ValueError("existing semantic owner authority mismatch")
        if self.semantic_owner_authority_identity != _SEMANTIC_OWNER_IDENTITY:
            raise ValueError("semantic owner authority mismatch")
        if (
            self.semantic_owner_verification_identity
            != _SEMANTIC_OWNER_VERIFICATION_IDENTITY
        ):
            raise ValueError("semantic owner verification mismatch")
        expected_counts = {
            "pattern_count": 15,
            "occurrence_count": 81,
            "existing_owner_pattern_count": 6,
            "existing_owner_occurrence_count": 10,
            "new_owner_pattern_count": 9,
            "new_owner_occurrence_count": 71,
        }
        for name, expected in expected_counts.items():
            value = getattr(self, name)
            _require_exact_int(name, value, positive=True)
            if value != expected:
                raise ValueError(f"{name} mismatch")
        if type(self.bindings) is not tuple:
            raise TypeError("bindings must be an exact tuple")
        if any(type(binding) is not CanonicalParameterLexicalBinding for binding in self.bindings):
            raise TypeError("bindings must contain exact lexical binding carriers")
        keys = tuple(
            (binding.primitive_id, binding.parameter_name, binding.source_value)
            for binding in self.bindings
        )
        if len(keys) != len(set(keys)):
            raise ValueError("duplicate lexical lookup key")
        if self.bindings != _expected_bindings():
            raise ValueError("lexical binding inventory or ordering mismatch")
        _require_identity("authority_identity", self.authority_identity)
        if self.authority_identity != _identity(_authority_projection(self)):
            raise ValueError("authority identity mismatch")

    def lookup(
        self,
        primitive_id: PrimitiveId,
        parameter_name: str,
        source_value: str,
    ) -> CanonicalParameterLexicalBinding:
        if type(primitive_id) is not PrimitiveId:
            raise TypeError("primitive_id must be an exact PrimitiveId")
        _require_exact_str("parameter_name", parameter_name)
        _require_exact_str("source_value", source_value)
        key = (primitive_id, parameter_name, source_value)
        for binding in self.bindings:
            if (
                binding.primitive_id,
                binding.parameter_name,
                binding.source_value,
            ) == key:
                return binding
        raise KeyError(key)


# The tuple order is the frozen authority order: PrimitiveId enum order,
# PrimitiveContract parameter order, then exact source-token first occurrence
# in R5 order.  Each node tuple retains R5 reconciliation/node order.
_SPECS: tuple[
    tuple[
        PrimitiveId,
        str,
        str,
        str,
        str,
        str,
        str,
        tuple[tuple[str, str], ...],
    ],
    ...,
] = (
    (
        PrimitiveId.COMPARE_MANIFEST_TREE,
        "mode",
        "missing",
        "MISSING",
        "EXISTING_OWNER_MAPPING",
        "ARTIFACT_MAPPING_PATH",
        "legacy_token_mappings.manifest_mode.missing",
        (("RECON_039", "n03_compare_manifest_tree"),),
    ),
    (
        PrimitiveId.COMPARE_MANIFEST_TREE,
        "mode",
        "hash_or_bytes",
        "HASH_OR_BYTES",
        "EXISTING_OWNER_MAPPING",
        "ARTIFACT_MAPPING_PATH",
        "legacy_token_mappings.manifest_mode.hash_or_bytes",
        (("RECON_056", "n03_compare_manifest_tree"),),
    ),
    (
        PrimitiveId.COMPARE_MANIFEST_TREE,
        "mode",
        "unexpected",
        "UNEXPECTED",
        "EXISTING_OWNER_MAPPING",
        "ARTIFACT_MAPPING_PATH",
        "legacy_token_mappings.manifest_mode.unexpected",
        (("RECON_059", "n03_compare_manifest_tree"),),
    ),
    (
        PrimitiveId.FILTER_DUPLICATE_CLASS,
        "class",
        "conflicting",
        "CONFLICTING",
        "EXISTING_OWNER_MAPPING",
        "ARTIFACT_MAPPING_PATH",
        "legacy_token_mappings.duplicate_class.conflicting",
        (
            ("RECON_003", "n04_filter_duplicate_class"),
            ("RECON_064", "n04_filter_duplicate_class"),
        ),
    ),
    (
        PrimitiveId.FILTER_DUPLICATE_CLASS,
        "class",
        "identical",
        "IDENTICAL",
        "EXISTING_OWNER_MAPPING",
        "ARTIFACT_MAPPING_PATH",
        "legacy_token_mappings.duplicate_class.identical",
        (
            ("RECON_004", "n04_filter_duplicate_class"),
            ("RECON_065", "n04_filter_duplicate_class"),
        ),
    ),
    (
        PrimitiveId.FILTER_DUPLICATE_CLASS,
        "class",
        "any",
        "ANY_DUPLICATE",
        "EXISTING_OWNER_MAPPING",
        "ARTIFACT_MAPPING_PATH",
        "legacy_token_mappings.duplicate_class.any",
        (
            ("RECON_011", "n04_filter_duplicate_class"),
            ("RECON_012", "n04_filter_duplicate_class"),
            ("RECON_013", "n04_filter_duplicate_class"),
        ),
    ),
    (
        PrimitiveId.GROUP_TABLE,
        "null_keys",
        "reject",
        "REJECT",
        "NEW_OWNER_ALIAS_DECISION",
        "OWNER_DECISION_IDENTITY",
        "sha256:e1fc4289e52df0eb1e124bc2f57cc4a72ee46b7b893679cd168032ed00220aba",
        (
            ("RECON_003", "n02_group_table"),
            ("RECON_004", "n02_group_table"),
            ("RECON_005", "n06_group_table"),
            ("RECON_006", "n06_group_table"),
            ("RECON_007", "n06_group_table"),
            ("RECON_009", "n06_group_table"),
            ("RECON_011", "n02_group_table"),
            ("RECON_012", "n02_group_table"),
            ("RECON_013", "n02_group_table"),
            ("RECON_024", "n03_group_table"),
            ("RECON_026", "n07_group_table"),
            ("RECON_027", "n07_group_table"),
            ("RECON_044", "n06_group_table"),
            ("RECON_051", "n06_group_table"),
            ("RECON_064", "n02_group_table"),
            ("RECON_065", "n02_group_table"),
        ),
    ),
    (
        PrimitiveId.INNER_JOIN,
        "cardinality",
        "one_to_many",
        "ONE_TO_MANY",
        "NEW_OWNER_ALIAS_DECISION",
        "OWNER_DECISION_IDENTITY",
        "sha256:d95f0bc464f5beb69c8f858918a1a18441733b3a93edd1393b8cced94b19261c",
        (
            ("RECON_005", "n05_inner_join"),
            ("RECON_006", "n05_inner_join"),
            ("RECON_007", "n05_inner_join"),
            ("RECON_009", "n05_inner_join"),
            ("RECON_014", "n03_inner_join"),
            ("RECON_044", "n05_inner_join"),
            ("RECON_045", "n03_inner_join"),
            ("RECON_051", "n05_inner_join"),
        ),
    ),
    (
        PrimitiveId.INNER_JOIN,
        "cardinality",
        "many_to_one",
        "MANY_TO_ONE",
        "NEW_OWNER_ALIAS_DECISION",
        "OWNER_DECISION_IDENTITY",
        "sha256:619512e73a1cdc790a75f569858a4f410f3b67ddbd90781cde719feb79e6a946",
        (
            ("RECON_019", "n04_inner_join"),
            ("RECON_052", "n04_inner_join"),
        ),
    ),
    (
        PrimitiveId.INNER_JOIN,
        "cardinality",
        "one_to_one",
        "ONE_TO_ONE",
        "NEW_OWNER_ALIAS_DECISION",
        "OWNER_DECISION_IDENTITY",
        "sha256:7cdc28abdfb1267870c91e281dd6513bac9814132ac99544fe4bb06e1191d747",
        (
            ("RECON_026", "n05_inner_join"),
            ("RECON_027", "n05_inner_join"),
            ("RECON_028", "n05_inner_join"),
            ("RECON_033", "n03_inner_join"),
        ),
    ),
    (
        PrimitiveId.INNER_JOIN,
        "cardinality",
        "many_to_many",
        "MANY_TO_MANY",
        "NEW_OWNER_ALIAS_DECISION",
        "OWNER_DECISION_IDENTITY",
        "sha256:1008e4e0e157218bfc26815619603a11c6137a4551a836beccb0a71d3bf29715",
        (
            ("RECON_026", "n06_inner_join"),
            ("RECON_027", "n06_inner_join"),
        ),
    ),
    (
        PrimitiveId.INNER_JOIN,
        "collision",
        "prefix source_id",
        "PREFIX_SOURCE_ID",
        "NEW_OWNER_ALIAS_DECISION",
        "OWNER_DECISION_IDENTITY",
        "sha256:ef4db8055d2787a2a4762fce6cd5bfe7ce316986a4fe2b3b108764cd85629537",
        (
            ("RECON_005", "n05_inner_join"),
            ("RECON_006", "n05_inner_join"),
            ("RECON_007", "n05_inner_join"),
            ("RECON_009", "n05_inner_join"),
            ("RECON_014", "n03_inner_join"),
            ("RECON_019", "n04_inner_join"),
            ("RECON_026", "n05_inner_join"),
            ("RECON_026", "n06_inner_join"),
            ("RECON_027", "n05_inner_join"),
            ("RECON_027", "n06_inner_join"),
            ("RECON_028", "n05_inner_join"),
            ("RECON_033", "n03_inner_join"),
            ("RECON_044", "n05_inner_join"),
            ("RECON_045", "n03_inner_join"),
            ("RECON_051", "n05_inner_join"),
            ("RECON_052", "n04_inner_join"),
        ),
    ),
    (
        PrimitiveId.INNER_JOIN,
        "null_keys",
        "reject",
        "REJECT",
        "NEW_OWNER_ALIAS_DECISION",
        "OWNER_DECISION_IDENTITY",
        "sha256:c7351570833b2f0c772fde602d7ab640c2947d69bd2cc4dae4238ec1f93d5802",
        (
            ("RECON_005", "n05_inner_join"),
            ("RECON_006", "n05_inner_join"),
            ("RECON_007", "n05_inner_join"),
            ("RECON_009", "n05_inner_join"),
            ("RECON_014", "n03_inner_join"),
            ("RECON_019", "n04_inner_join"),
            ("RECON_026", "n05_inner_join"),
            ("RECON_026", "n06_inner_join"),
            ("RECON_027", "n05_inner_join"),
            ("RECON_027", "n06_inner_join"),
            ("RECON_028", "n05_inner_join"),
            ("RECON_033", "n03_inner_join"),
            ("RECON_044", "n05_inner_join"),
            ("RECON_045", "n03_inner_join"),
            ("RECON_051", "n05_inner_join"),
            ("RECON_052", "n04_inner_join"),
        ),
    ),
    (
        PrimitiveId.JSON_POINTER_GET,
        "expected_type",
        "Integer",
        "INTEGER",
        "NEW_OWNER_ALIAS_DECISION",
        "OWNER_DECISION_IDENTITY",
        "sha256:d88daaa95074f92b52854666361b6fe535f271987e302c1a05cef35079abf6d2",
        (
            ("RECON_015", "n02_json_pointer_get"),
            ("RECON_016", "n02_json_pointer_get"),
            ("RECON_017", "n02_json_pointer_get"),
            ("RECON_018", "n02_json_pointer_get"),
            ("RECON_021", "n02_json_pointer_get"),
            ("RECON_022", "n02_json_pointer_get"),
        ),
    ),
    (
        PrimitiveId.JSON_POINTER_GET,
        "expected_type",
        "SHA256Hex",
        "SHA256_HEX",
        "NEW_OWNER_ALIAS_DECISION",
        "OWNER_DECISION_IDENTITY",
        "sha256:e439c2ea87c94569fe9a2b0ebc08779f8424c4d071c37d94d9377b1b8aa0aea7",
        (("RECON_023", "n05_json_pointer_get"),),
    ),
)


def _make_binding(
    spec: tuple[
        PrimitiveId,
        str,
        str,
        str,
        str,
        str,
        str,
        tuple[tuple[str, str], ...],
    ],
) -> CanonicalParameterLexicalBinding:
    (
        primitive_id,
        parameter_name,
        source_value,
        target_contract_literal,
        disposition,
        reference_kind,
        reference_value,
        affected_nodes,
    ) = spec
    owner_identity = (
        _EXISTING_OWNER_IDENTITY
        if disposition == "EXISTING_OWNER_MAPPING"
        else _SEMANTIC_OWNER_IDENTITY
    )
    values: dict[str, Any] = {
        "primitive_id": primitive_id,
        "parameter_name": parameter_name,
        "source_value": source_value,
        "source_value_kind": "UTF8_STRING",
        "target_contract_literal": target_contract_literal,
        "source_authority_identity": _SOURCE_LEDGER_IDENTITY,
        "target_contract_authority_identity": _PRIMITIVE_CONTRACT_IDENTITY,
        "target_contract_version": 1,
        "semantic_owner_authority_identity": owner_identity,
        "semantic_owner_reference_kind": reference_kind,
        "semantic_owner_reference_value": reference_value,
        "disposition": disposition,
        "affected_node_identities": affected_nodes,
        "affected_occurrence_count": len(affected_nodes),
    }
    provisional = object.__new__(CanonicalParameterLexicalBinding)
    for name, value in values.items():
        object.__setattr__(provisional, name, value)
    values["binding_identity"] = _identity(_binding_projection(provisional))
    return CanonicalParameterLexicalBinding(**values)


def _expected_bindings() -> tuple[CanonicalParameterLexicalBinding, ...]:
    return tuple(_make_binding(spec) for spec in _SPECS)


def build_canonical_parameter_lexical_authority(
    source_ledger_authority_identity: str,
    primitive_contract_authority_identity: str,
    existing_owner_authority_identity: str,
    semantic_owner_authority_identity: str,
    semantic_owner_verification_identity: str,
) -> CanonicalParameterLexicalAuthority:
    if source_ledger_authority_identity != _SOURCE_LEDGER_IDENTITY:
        raise ValueError("source ledger authority mismatch")
    if primitive_contract_authority_identity != _PRIMITIVE_CONTRACT_IDENTITY:
        raise ValueError("primitive contract authority mismatch")
    if existing_owner_authority_identity != _EXISTING_OWNER_IDENTITY:
        raise ValueError("existing semantic owner authority mismatch")
    if semantic_owner_authority_identity != _SEMANTIC_OWNER_IDENTITY:
        raise ValueError("semantic owner authority mismatch")
    if (
        semantic_owner_verification_identity
        != _SEMANTIC_OWNER_VERIFICATION_IDENTITY
    ):
        raise ValueError("semantic owner verification mismatch")

    bindings = _expected_bindings()
    values: dict[str, Any] = {
        "authority_kind": _AUTHORITY_KIND,
        "schema_version": 1,
        "authority_version": 1,
        "source_ledger_authority_identity": source_ledger_authority_identity,
        "primitive_contract_authority_identity": (
            primitive_contract_authority_identity
        ),
        "primitive_contract_version": 1,
        "existing_owner_authority_identity": existing_owner_authority_identity,
        "semantic_owner_authority_identity": semantic_owner_authority_identity,
        "semantic_owner_verification_identity": (
            semantic_owner_verification_identity
        ),
        "pattern_count": 15,
        "occurrence_count": 81,
        "existing_owner_pattern_count": 6,
        "existing_owner_occurrence_count": 10,
        "new_owner_pattern_count": 9,
        "new_owner_occurrence_count": 71,
        "bindings": bindings,
    }
    provisional = object.__new__(CanonicalParameterLexicalAuthority)
    for name, value in values.items():
        object.__setattr__(provisional, name, value)
    values["authority_identity"] = _identity(_authority_projection(provisional))
    return CanonicalParameterLexicalAuthority(**values)
