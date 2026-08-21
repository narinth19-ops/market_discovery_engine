"""RED contract for the A10 canonical-parameter lexical binding authority."""

from __future__ import annotations

from dataclasses import FrozenInstanceError, fields, replace
import importlib
import inspect

import pytest

from src.research.temporal_stability.primitive_contract_domain import PrimitiveId


MODULE = (
    "src.research.temporal_stability."
    "canonical_parameter_lexical_binding_authority"
)
PUBLIC_API = (
    "CanonicalParameterLexicalBinding",
    "CanonicalParameterLexicalAuthority",
    "build_canonical_parameter_lexical_authority",
)

SOURCE_LEDGER_IDENTITY = (
    "sha256:78f882ef0ba96db5a81dd55f4dab6d05ffb545dc4ab269faa04beb99af9f0fd4"
)
PRIMITIVE_CONTRACT_IDENTITY = (
    "sha256:7e0be3b0089629ff0b55678ea89f6da61f365eefbd7ca73cafb448a5f3ddddf2"
)
EXISTING_OWNER_IDENTITY = (
    "sha256:bd401765dc579ca3332a8103fcbe610df1360953b94290ded72a3e779406d144"
)
SEMANTIC_OWNER_IDENTITY = (
    "sha256:1898a9471d79765209f2998fc1a9b6469726123c2ad71c86ebe99828b595e439"
)
SEMANTIC_OWNER_VERIFICATION_IDENTITY = (
    "sha256:cbee2319bb6e5b74ac2c0f04537a1b3daf51d4c5b2d0238cb1809aad404a46f7"
)

BINDING_FIELDS = (
    "primitive_id",
    "parameter_name",
    "source_value",
    "source_value_kind",
    "target_contract_literal",
    "source_authority_identity",
    "target_contract_authority_identity",
    "target_contract_version",
    "semantic_owner_authority_identity",
    "semantic_owner_reference_kind",
    "semantic_owner_reference_value",
    "disposition",
    "affected_node_identities",
    "affected_occurrence_count",
    "binding_identity",
)
AUTHORITY_FIELDS = (
    "authority_kind",
    "schema_version",
    "authority_version",
    "source_ledger_authority_identity",
    "primitive_contract_authority_identity",
    "primitive_contract_version",
    "existing_owner_authority_identity",
    "semantic_owner_authority_identity",
    "semantic_owner_verification_identity",
    "pattern_count",
    "occurrence_count",
    "existing_owner_pattern_count",
    "existing_owner_occurrence_count",
    "new_owner_pattern_count",
    "new_owner_occurrence_count",
    "bindings",
    "authority_identity",
)

# PrimitiveId enum order, then PrimitiveContract parameter order, then exact
# source-token first occurrence in R5 authority order.  Target-literal order is
# deliberately absent from this ordering contract.
EXPECTED_TRANSITIONS = (
    (PrimitiveId.COMPARE_MANIFEST_TREE, "mode", "missing", "MISSING"),
    (
        PrimitiveId.COMPARE_MANIFEST_TREE,
        "mode",
        "hash_or_bytes",
        "HASH_OR_BYTES",
    ),
    (PrimitiveId.COMPARE_MANIFEST_TREE, "mode", "unexpected", "UNEXPECTED"),
    (
        PrimitiveId.FILTER_DUPLICATE_CLASS,
        "class",
        "conflicting",
        "CONFLICTING",
    ),
    (
        PrimitiveId.FILTER_DUPLICATE_CLASS,
        "class",
        "identical",
        "IDENTICAL",
    ),
    (PrimitiveId.FILTER_DUPLICATE_CLASS, "class", "any", "ANY_DUPLICATE"),
    (PrimitiveId.GROUP_TABLE, "null_keys", "reject", "REJECT"),
    (
        PrimitiveId.INNER_JOIN,
        "cardinality",
        "one_to_many",
        "ONE_TO_MANY",
    ),
    (
        PrimitiveId.INNER_JOIN,
        "cardinality",
        "many_to_one",
        "MANY_TO_ONE",
    ),
    (
        PrimitiveId.INNER_JOIN,
        "cardinality",
        "one_to_one",
        "ONE_TO_ONE",
    ),
    (
        PrimitiveId.INNER_JOIN,
        "cardinality",
        "many_to_many",
        "MANY_TO_MANY",
    ),
    (
        PrimitiveId.INNER_JOIN,
        "collision",
        "prefix source_id",
        "PREFIX_SOURCE_ID",
    ),
    (PrimitiveId.INNER_JOIN, "null_keys", "reject", "REJECT"),
    (PrimitiveId.JSON_POINTER_GET, "expected_type", "Integer", "INTEGER"),
    (
        PrimitiveId.JSON_POINTER_GET,
        "expected_type",
        "SHA256Hex",
        "SHA256_HEX",
    ),
)


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(f"A10 lexical binding authority is missing: {error}")


def _build(**changes: object):
    values: dict[str, object] = {
        "source_ledger_authority_identity": SOURCE_LEDGER_IDENTITY,
        "primitive_contract_authority_identity": PRIMITIVE_CONTRACT_IDENTITY,
        "existing_owner_authority_identity": EXISTING_OWNER_IDENTITY,
        "semantic_owner_authority_identity": SEMANTIC_OWNER_IDENTITY,
        "semantic_owner_verification_identity": (
            SEMANTIC_OWNER_VERIFICATION_IDENTITY
        ),
    }
    values.update(changes)
    return _module().build_canonical_parameter_lexical_authority(**values)


def _reconstruct(authority, **changes: object):
    values = {
        field.name: getattr(authority, field.name)
        for field in fields(authority)
    }
    values.update(changes)
    return _module().CanonicalParameterLexicalAuthority(**values)


def test_public_api_is_exact() -> None:
    assert _module().__all__ == PUBLIC_API


def test_carriers_are_frozen_dataclasses_with_exact_fields() -> None:
    module = _module()
    authority = _build()
    binding = authority.bindings[0]

    assert tuple(field.name for field in fields(binding)) == BINDING_FIELDS
    assert tuple(field.name for field in fields(authority)) == AUTHORITY_FIELDS
    with pytest.raises(FrozenInstanceError):
        binding.source_value = "changed"
    with pytest.raises(FrozenInstanceError):
        authority.bindings = ()


def test_authority_inventory_counts_are_exact() -> None:
    authority = _build()

    assert authority.authority_kind == (
        "MDE_RECONCILIATION_CANONICAL_PARAMETER_LEXICAL_BINDINGS"
    )
    assert authority.schema_version == 1
    assert authority.authority_version == 1
    assert authority.pattern_count == 15
    assert authority.occurrence_count == 81
    assert authority.existing_owner_pattern_count == 6
    assert authority.existing_owner_occurrence_count == 10
    assert authority.new_owner_pattern_count == 9
    assert authority.new_owner_occurrence_count == 71
    assert len(authority.bindings) == 15


def test_parent_authority_uses_current_r6_primitive_contract_authority() -> None:
    from src.research.temporal_stability.primitive_contract_registry import (
        get_primitive_contract_authority_identity,
    )

    assert PRIMITIVE_CONTRACT_IDENTITY == (
        get_primitive_contract_authority_identity()
    )



def test_parent_authority_inventory_is_exact() -> None:
    authority = _build()

    assert authority.source_ledger_authority_identity == SOURCE_LEDGER_IDENTITY
    assert authority.primitive_contract_authority_identity == (
        PRIMITIVE_CONTRACT_IDENTITY
    )
    assert authority.primitive_contract_version == 1
    assert authority.existing_owner_authority_identity == EXISTING_OWNER_IDENTITY
    assert authority.semantic_owner_authority_identity == SEMANTIC_OWNER_IDENTITY
    assert authority.semantic_owner_verification_identity == (
        SEMANTIC_OWNER_VERIFICATION_IDENTITY
    )


def test_transition_inventory_and_corrected_order_are_exact() -> None:
    authority = _build()

    actual = tuple(
        (
            binding.primitive_id,
            binding.parameter_name,
            binding.source_value,
            binding.target_contract_literal,
        )
        for binding in authority.bindings
    )
    assert actual == EXPECTED_TRANSITIONS


def test_binding_value_and_node_carriers_are_exactly_immutable() -> None:
    for binding in _build().bindings:
        assert type(binding.primitive_id) is PrimitiveId
        assert type(binding.parameter_name) is str
        assert type(binding.source_value) is str
        assert binding.source_value_kind == "UTF8_STRING"
        assert type(binding.affected_node_identities) is tuple
        assert all(
            type(node) is tuple
            and len(node) == 2
            and all(type(member) is str for member in node)
            for node in binding.affected_node_identities
        )
        assert binding.affected_occurrence_count == len(
            binding.affected_node_identities
        )


def test_owner_partition_and_references_are_exact() -> None:
    authority = _build()
    existing = tuple(
        binding
        for binding in authority.bindings
        if binding.disposition == "EXISTING_OWNER_MAPPING"
    )
    new = tuple(
        binding
        for binding in authority.bindings
        if binding.disposition == "NEW_OWNER_ALIAS_DECISION"
    )

    assert len(existing) == 6
    assert sum(item.affected_occurrence_count for item in existing) == 10
    assert all(
        item.semantic_owner_authority_identity == EXISTING_OWNER_IDENTITY
        and item.semantic_owner_reference_kind == "ARTIFACT_MAPPING_PATH"
        for item in existing
    )
    assert len(new) == 9
    assert sum(item.affected_occurrence_count for item in new) == 71
    assert all(
        item.semantic_owner_authority_identity == SEMANTIC_OWNER_IDENTITY
        and item.semantic_owner_reference_kind == "OWNER_DECISION_IDENTITY"
        and item.semantic_owner_reference_value.startswith("sha256:")
        for item in new
    )


def test_lookup_uses_exact_three_part_key() -> None:
    authority = _build()

    binding = authority.lookup(
        PrimitiveId.JSON_POINTER_GET,
        "expected_type",
        "SHA256Hex",
    )
    assert binding.target_contract_literal == "SHA256_HEX"


@pytest.mark.parametrize(
    ("primitive_id", "parameter_name", "source_value"),
    (
        (PrimitiveId.JSON_POINTER_GET, "expected_type", "sha256hex"),
        (PrimitiveId.JSON_POINTER_GET, "expected_type", "SHA256HEX"),
        (PrimitiveId.JSON_POINTER_GET, "expected_type", " SHA256Hex"),
        (PrimitiveId.JSON_POINTER_GET, "expected_type", "SHA256Hex "),
        (PrimitiveId.INNER_JOIN, "collision", "prefix_source_id"),
        (PrimitiveId.INNER_JOIN, "collision", "PREFIX SOURCE_ID"),
        (PrimitiveId.GROUP_TABLE, "null_keys", "REJECT"),
    ),
)
def test_lookup_rejects_normalized_inferred_and_fallback_tokens(
    primitive_id: PrimitiveId,
    parameter_name: str,
    source_value: str,
) -> None:
    with pytest.raises(KeyError):
        _build().lookup(primitive_id, parameter_name, source_value)


def test_lookup_rejects_missing_binding() -> None:
    with pytest.raises(KeyError):
        _build().lookup(PrimitiveId.INTEGER_ADD, "mode", "missing")


def test_lookup_signature_exposes_no_normalization_or_runtime_hook() -> None:
    parameters = inspect.signature(
        _module().CanonicalParameterLexicalAuthority.lookup
    ).parameters
    assert tuple(parameters) == (
        "self",
        "primitive_id",
        "parameter_name",
        "source_value",
    )
    prohibited = {
        "normalize",
        "casefold",
        "strip",
        "fallback",
        "handler",
        "dispatch",
        "runtime",
    }
    assert prohibited.isdisjoint(parameters)


def test_binding_and_authority_identities_are_deterministic() -> None:
    first = _build()
    second = _build()

    assert first == second
    assert first is not second
    assert first.authority_identity == second.authority_identity
    assert tuple(item.binding_identity for item in first.bindings) == tuple(
        item.binding_identity for item in second.bindings
    )
    for identity in (
        first.authority_identity,
        *(item.binding_identity for item in first.bindings),
    ):
        assert type(identity) is str
        assert identity.startswith("sha256:")
        assert len(identity) == 71
        assert identity[7:] == identity[7:].lower()


def test_binding_identity_rejects_altered_projection() -> None:
    binding = _build().bindings[0]

    with pytest.raises(ValueError):
        _module().CanonicalParameterLexicalBinding(
            **{
                field.name: (
                    "sha256:" + "0" * 64
                    if field.name == "binding_identity"
                    else getattr(binding, field.name)
                )
                for field in fields(binding)
            }
        )


def test_authority_identity_rejects_altered_projection() -> None:
    authority = _build()

    with pytest.raises(ValueError):
        _reconstruct(authority, authority_identity="sha256:" + "0" * 64)


def test_duplicate_lookup_key_fails_closed() -> None:
    authority = _build()

    with pytest.raises(ValueError):
        _reconstruct(
            authority,
            bindings=(
                authority.bindings[0],
                authority.bindings[0],
                *authority.bindings[2:],
            ),
        )


def test_wrong_semantic_owner_identity_fails_closed() -> None:
    with pytest.raises(ValueError):
        _build(semantic_owner_authority_identity="sha256:" + "0" * 64)


def test_wrong_semantic_owner_verification_identity_fails_closed() -> None:
    with pytest.raises(ValueError):
        _build(semantic_owner_verification_identity="sha256:" + "0" * 64)


def test_wrong_contract_literal_fails_closed() -> None:
    authority = _build()

    with pytest.raises(ValueError):
        replace(
            authority.bindings[0],
            target_contract_literal="missing",
        )


def test_wrong_occurrence_inventory_fails_closed() -> None:
    authority = _build()

    with pytest.raises(ValueError):
        replace(
            authority.bindings[0],
            affected_node_identities=(
                authority.bindings[0].affected_node_identities[:-1]
            ),
            affected_occurrence_count=(
                authority.bindings[0].affected_occurrence_count - 1
            ),
        )


def test_wrong_binding_order_fails_closed() -> None:
    authority = _build()

    with pytest.raises(ValueError):
        _reconstruct(
            authority,
            bindings=(authority.bindings[1], authority.bindings[0], *authority.bindings[2:]),
        )


def test_extra_binding_fails_closed() -> None:
    authority = _build()

    with pytest.raises(ValueError):
        _reconstruct(authority, bindings=(*authority.bindings, authority.bindings[0]))


def test_missing_binding_fails_closed() -> None:
    authority = _build()

    with pytest.raises(ValueError):
        _reconstruct(authority, bindings=authority.bindings[:-1])


def test_mutable_binding_or_node_inventory_is_rejected() -> None:
    authority = _build()
    binding = authority.bindings[0]

    with pytest.raises(TypeError):
        _reconstruct(authority, bindings=list(authority.bindings))
    with pytest.raises(TypeError):
        _module().CanonicalParameterLexicalBinding(
            **{
                field.name: (
                    list(binding.affected_node_identities)
                    if field.name == "affected_node_identities"
                    else getattr(binding, field.name)
                )
                for field in fields(binding)
            }
        )


def test_builder_exposes_no_runtime_handler_or_normalization_inputs() -> None:
    parameters = inspect.signature(
        _module().build_canonical_parameter_lexical_authority
    ).parameters
    assert set(parameters) == {
        "source_ledger_authority_identity",
        "primitive_contract_authority_identity",
        "existing_owner_authority_identity",
        "semantic_owner_authority_identity",
        "semantic_owner_verification_identity",
    }
    prohibited = {
        "runtime",
        "dispatch",
        "handler",
        "execution",
        "evidence",
        "normalize",
        "casefold",
        "strip",
        "fallback",
        "environment",
        "timestamp",
    }
    assert prohibited.isdisjoint(parameters)
