"""RED contract for the A9 canonical parameter owner authority."""

from __future__ import annotations

from dataclasses import FrozenInstanceError, fields
import importlib
import inspect

import pytest


MODULE = "src.research.temporal_stability.canonical_parameter_authority"
PUBLIC_API = (
    "CanonicalParameterBinding",
    "CanonicalParameterAuthority",
    "build_canonical_parameter_authority",
)
SOURCE_LEDGER_IDENTITY = (
    "sha256:c9888bc8fd323e104cd5672d83ffe6c03231f5e00c20160b07bb6d8b9c95fd48"
)
PRIMITIVE_CONTRACT_IDENTITY = (
    "sha256:7e0be3b0089629ff0b55678ea89f6da61f365eefbd7ca73cafb448a5f3ddddf2"
)
SEMANTIC_INTENT = "RENDER_INTEGRITY_EVIDENCE_GATE"
DECISION_BASIS = (
    "METHODOLOGY_RENDER_EQUIVALENCE_REQUIRED",
    "EXECUTIVE_RENDER_EQUIVALENCE_REQUIRED",
    "BOTH_CHECKS_REQUIRED_FOR_RECONCILIATION_SUCCESS",
)
BINDING_FIELDS = (
    "reconciliation_id",
    "node_id",
    "primitive_id",
    "parameter_name",
    "canonical_value",
    "declared_value_type",
    "primitive_contract_authority_identity",
    "primitive_contract_version",
    "source_ledger_authority_identity",
    "authority_version",
    "semantic_intent",
    "decision_basis",
    "binding_identity",
)
AUTHORITY_FIELDS = (
    "authority_kind",
    "schema_version",
    "authority_version",
    "source_ledger_authority_identity",
    "primitive_contract_authority_identity",
    "bindings",
    "authority_identity",
)


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(f"A9 canonical parameter authority is missing: {error}")


def _build(**changes: object):
    values: dict[str, object] = {
        "canonical_value": 2,
        "semantic_intent": SEMANTIC_INTENT,
        "decision_basis": DECISION_BASIS,
        "source_ledger_authority_identity": SOURCE_LEDGER_IDENTITY,
        "primitive_contract_authority_identity": PRIMITIVE_CONTRACT_IDENTITY,
    }
    values.update(changes)
    return _module().build_canonical_parameter_authority(**values)


def test_public_api_is_exact() -> None:
    assert _module().__all__ == PUBLIC_API


def test_carriers_are_frozen_dataclasses_with_exact_fields() -> None:
    module = _module()
    authority = _build()
    binding = authority.bindings[0]

    assert tuple(field.name for field in fields(module.CanonicalParameterBinding)) == BINDING_FIELDS
    assert tuple(field.name for field in fields(module.CanonicalParameterAuthority)) == AUTHORITY_FIELDS
    with pytest.raises(FrozenInstanceError):
        binding.canonical_value = 1
    with pytest.raises(FrozenInstanceError):
        authority.bindings = ()


def test_exact_single_binding_inventory_is_frozen() -> None:
    authority = _build()

    assert type(authority.bindings) is tuple
    assert len(authority.bindings) == 1
    binding = authority.bindings[0]
    assert (
        binding.reconciliation_id,
        binding.node_id,
        binding.primitive_id,
        binding.parameter_name,
    ) == (
        "RECON_038",
        "n08_boolean_all",
        "BOOLEAN_ALL",
        "minimum_inputs",
    )


def test_owner_approved_canonical_value_is_exactly_two() -> None:
    binding = _build().bindings[0]

    assert type(binding.canonical_value) is int
    assert binding.canonical_value == 2
    assert binding.declared_value_type == "INTEGER"


def test_semantic_intent_and_decision_basis_are_exact() -> None:
    binding = _build().bindings[0]

    assert binding.semantic_intent == SEMANTIC_INTENT
    assert binding.decision_basis == DECISION_BASIS
    assert type(binding.decision_basis) is tuple


def test_parent_authorities_are_exact() -> None:
    authority = _build()
    binding = authority.bindings[0]

    assert authority.authority_kind == "MDE_RECONCILIATION_CANONICAL_PARAMETER_BINDINGS"
    assert authority.schema_version == 1
    assert authority.authority_version == 1
    assert authority.source_ledger_authority_identity == SOURCE_LEDGER_IDENTITY
    assert authority.primitive_contract_authority_identity == PRIMITIVE_CONTRACT_IDENTITY
    assert binding.source_ledger_authority_identity == SOURCE_LEDGER_IDENTITY
    assert binding.primitive_contract_authority_identity == PRIMITIVE_CONTRACT_IDENTITY
    assert binding.primitive_contract_version == 1
    assert binding.authority_version == 1


def test_binding_and_authority_identities_are_deterministic() -> None:
    first = _build()
    second = _build()

    assert first is not second
    assert first == second
    assert first.bindings[0].binding_identity == second.bindings[0].binding_identity
    assert first.authority_identity == second.authority_identity
    for identity in (first.bindings[0].binding_identity, first.authority_identity):
        assert identity.startswith("sha256:")
        assert len(identity) == 71


def test_authority_identity_binds_parent_authorities_and_binding() -> None:
    authority = _build()

    with pytest.raises(ValueError):
        _module().CanonicalParameterAuthority(
            authority_kind=authority.authority_kind,
            schema_version=authority.schema_version,
            authority_version=authority.authority_version,
            source_ledger_authority_identity=authority.source_ledger_authority_identity,
            primitive_contract_authority_identity=authority.primitive_contract_authority_identity,
            bindings=authority.bindings,
            authority_identity="sha256:" + "0" * 64,
        )


def test_identity_changes_when_decision_basis_changes() -> None:
    first = _build()
    changed = _build(
        decision_basis=(
            "METHODOLOGY_RENDER_EQUIVALENCE_REQUIRED",
            "EXECUTIVE_RENDER_EQUIVALENCE_REQUIRED",
            "BOTH_CHECKS_REQUIRED_FOR_RECONCILIATION_SUCCESS",
            "OWNER_DECISION_REVISION",
        )
    )

    assert first.bindings[0].binding_identity != changed.bindings[0].binding_identity
    assert first.authority_identity != changed.authority_identity


@pytest.mark.parametrize("canonical_value", (0, 1))
def test_unapproved_canonical_values_are_rejected(canonical_value: int) -> None:
    with pytest.raises(ValueError):
        _build(canonical_value=canonical_value)


@pytest.mark.parametrize("invalid", (True, False, 2.0, "2", None))
def test_wrong_canonical_value_carriers_are_rejected(invalid: object) -> None:
    with pytest.raises(TypeError):
        _build(canonical_value=invalid)


def test_authority_requires_explicit_semantic_decision() -> None:
    signature = inspect.signature(_module().build_canonical_parameter_authority)

    assert signature.parameters["canonical_value"].default is inspect.Parameter.empty
    assert signature.parameters["semantic_intent"].default is inspect.Parameter.empty
    assert signature.parameters["decision_basis"].default is inspect.Parameter.empty
    with pytest.raises((TypeError, ValueError)):
        _build(semantic_intent="")
    with pytest.raises((TypeError, ValueError)):
        _build(decision_basis=())


@pytest.mark.parametrize(
    "decision_basis",
    (
        ("COPIED_FROM_HISTORICAL_PRIMITIVE_REGISTRY",),
        ("INFERRED_FROM_INPUT_CARDINALITY",),
        ("DEFAULT_MINIMUM_INPUTS",),
        ("COERCED_FROM_STRING",),
        ("NORMALIZED_PARAMETER_VALUE",),
    ),
)
def test_prohibited_decision_bases_are_rejected(
    decision_basis: tuple[str, ...],
) -> None:
    with pytest.raises(ValueError):
        _build(decision_basis=decision_basis)


@pytest.mark.parametrize(
    ("name", "invalid"),
    (
        ("source_ledger_authority_identity", "sha256:" + "0" * 64),
        ("primitive_contract_authority_identity", "sha256:" + "0" * 64),
        ("source_ledger_authority_identity", 1),
        ("primitive_contract_authority_identity", None),
    ),
)
def test_invalid_parent_authorities_fail_closed(name: str, invalid: object) -> None:
    with pytest.raises((TypeError, ValueError)):
        _build(**{name: invalid})


def test_mutable_decision_basis_is_rejected() -> None:
    with pytest.raises(TypeError):
        _build(decision_basis=list(DECISION_BASIS))


def test_builder_exposes_no_side_effect_or_runtime_inputs() -> None:
    parameters = inspect.signature(
        _module().build_canonical_parameter_authority
    ).parameters
    prohibited = {
        "path",
        "filesystem",
        "timestamp",
        "environment",
        "runtime_state",
        "historical_value",
        "input_count",
        "dispatch",
        "handler",
        "execution",
        "evidence",
        "result",
        "output_path",
    }

    assert prohibited.isdisjoint(parameters)


def test_builder_does_not_cross_runtime_or_filesystem_boundaries(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _module()

    def prohibited(*args: object, **kwargs: object) -> object:
        raise AssertionError("canonical parameter authority crossed a prohibited boundary")

    for name in (
        "open",
        "execute_primitive",
        "build_runtime_dispatch_registry",
        "PrimitiveExecutionResult",
        "PrimitiveExecutionEvidencePackage",
    ):
        if hasattr(module, name):
            monkeypatch.setattr(module, name, prohibited)

    authority = _build()
    assert authority.bindings[0].canonical_value == 2
