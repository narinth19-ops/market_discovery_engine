from __future__ import annotations

import ast
import hashlib
import inspect
import os
import socket
import stat
import tempfile
from dataclasses import FrozenInstanceError, fields, is_dataclass, replace
from pathlib import Path

import pytest

import src.research.temporal_stability.runtime_observations as runtime
from src.research.temporal_stability.runtime_observation_authority import (
    build_runtime_authority_request,
    build_runtime_observation_authority,
)
from src.research.temporal_stability.runtime_observations import (
    PackageTreeEntry,
    RuntimeObservationAuthority,
    RuntimeObservationValidationError,
    RuntimePackageObservation,
    validate_runtime_observation_authority,
    validate_runtime_package_observation,
)
from src.research.temporal_stability.source_contract_domain import (
    A1FailureCode,
    FuturePackageContractAuthority,
    RuntimeEntryOrdering,
    RuntimeObservationContract,
    RuntimeObservationRole,
    RuntimePathContract,
    SourceCategory,
)
from src.research.temporal_stability.source_contract_registry import (
    get_future_package_contract_authority,
    get_source_contract,
)


PUBLIC_EXPORTS = (
    "PackageTreeEntry",
    "RuntimeObservationAuthority",
    "RuntimeObservationValidationError",
    "RuntimePackageObservation",
    "ValidatedFuturePackageObservation",
    "ValidatedRuntimeObservationPair",
    "build_runtime_package_observation",
    "validate_future_package_observation",
    "validate_independent_runtime_observation_pair",
    "validate_runtime_observation_authority",
    "validate_runtime_package_observation",
)
AUTHORITY_FIELDS = (
    "authority_contract_version",
    "source_id",
    "issuer_identity",
    "issuer_contract_version",
    "issuer_evidence_identity",
    "issued_payload_identity",
    "execution_identity",
    "scientific_run_identity",
    "implementation_identity",
    "package_instance_identity",
    "generation_provenance_identity",
    "frozen_input_identities",
    "operational_root_fingerprint",
    "package_contract_identity",
    "package_contract_version",
    "expected_inventory",
    "entry_ordering",
    "authenticated",
    "authority_identity",
)
ENTRY_FIELDS = (
    "relative_path",
    "byte_count",
    "sha256",
    "content_bytes",
)
OBSERVATION_FIELDS = (
    "source_id",
    "runtime_contract_version",
    "role",
    "authority",
    "entries",
)
DEFERRED_SYMBOLS = (
    "RuntimeObservationEvaluation",
)


def _identity(label: str) -> str:
    return f"sha256:{hashlib.sha256(label.encode('utf-8')).hexdigest()}"


def _entry(path: str = "a.txt", content: bytes = b"a") -> PackageTreeEntry:
    return PackageTreeEntry(
        relative_path=path,
        byte_count=len(content),
        sha256=hashlib.sha256(content).hexdigest(),
        content_bytes=content,
    )


def _authority(
    source_id: str = "S08",
    *,
    expected_inventory: tuple[str, ...] = ("a.txt",),
    execution_identity: str | None = None,
    scientific_run_identity: str | None = None,
    implementation_identity: str | None = None,
    package_instance_identity: str | None = None,
    generation_provenance_identity: str | None = None,
    frozen_input_identities: tuple[str, ...] | None = None,
    operational_root_fingerprint: str = "opaque-root-fingerprint",
) -> RuntimeObservationAuthority:
    request = build_runtime_authority_request(
        source_id=source_id,
        execution_identity=execution_identity or _identity("execution"),
        scientific_run_identity=scientific_run_identity or _identity("scientific-run"),
        implementation_identity=implementation_identity or _identity("implementation"),
        package_instance_identity=(
            package_instance_identity or _identity("package-instance")
        ),
        generation_provenance_identity=(
            generation_provenance_identity or _identity("generation-provenance")
        ),
        frozen_input_identities=(
            frozen_input_identities
            if frozen_input_identities is not None
            else tuple(sorted((_identity("input-a"), _identity("input-b"))))
        ),
        operational_root_fingerprint=operational_root_fingerprint,
        requested_inventory=expected_inventory,
    )
    return build_runtime_observation_authority(request)


def _observation(
    source_id: str = "S08",
    *,
    authority: RuntimeObservationAuthority | None = None,
    entries: tuple[PackageTreeEntry, ...] = (_entry(),),
) -> RuntimePackageObservation:
    contract = get_source_contract(source_id).runtime_observation_contract
    assert contract is not None
    return RuntimePackageObservation(
        source_id=source_id,
        runtime_contract_version=contract.runtime_contract_version,
        role=contract.role,
        authority=authority or _authority(source_id),
        entries=entries,
    )


def _forge_authority(
    authority: RuntimeObservationAuthority,
    **changes: object,
) -> RuntimeObservationAuthority:
    """Build deliberately forged evidence for negative validation tests."""
    forged = object.__new__(RuntimeObservationAuthority)
    for field in fields(RuntimeObservationAuthority):
        object.__setattr__(
            forged,
            field.name,
            changes.get(field.name, getattr(authority, field.name)),
        )
    return forged


def _assert_code(
    error: pytest.ExceptionInfo[RuntimeObservationValidationError],
    expected: A1FailureCode,
) -> None:
    assert error.value.failure_code is expected


SUPPORTED_RUNTIME_VERSION_BY_ROLE = {
    RuntimeObservationRole.BASELINE: 1,
    RuntimeObservationRole.INDEPENDENT_RERUN: 1,
    RuntimeObservationRole.FUTURE_TEMPORAL_PACKAGE: 2,
}


def _inject_runtime_contract(
    monkeypatch: pytest.MonkeyPatch,
    source_id: str,
    *,
    runtime_contract_version: int,
) -> RuntimeObservationContract:
    source = get_source_contract(source_id)
    contract = source.runtime_observation_contract
    assert contract is not None
    replacement = replace(
        contract,
        runtime_contract_version=runtime_contract_version,
    )
    replacement_source = replace(
        source,
        runtime_observation_contract=replacement,
    )
    monkeypatch.setattr(
        runtime,
        "get_source_contract",
        lambda requested_source_id: (
            replacement_source
            if requested_source_id == source_id
            else get_source_contract(requested_source_id)
        ),
    )
    return replacement


def _entries_for_runtime_contract(
    contract: RuntimeObservationContract,
) -> tuple[PackageTreeEntry, ...]:
    paths = contract.declared_inventory or ("a.txt",)
    return tuple(_entry(path, path.encode("utf-8")) for path in paths)


def _matching_observation_for_runtime_contract(
    source_id: str,
    contract: RuntimeObservationContract,
) -> RuntimePackageObservation:
    return RuntimePackageObservation(
        source_id=source_id,
        runtime_contract_version=contract.runtime_contract_version,
        role=contract.role,
        authority=_authority(
            source_id,
            expected_inventory=contract.declared_inventory or ("a.txt",),
        ),
        entries=_entries_for_runtime_contract(contract),
    )


def test_runtime_observation_public_exports_are_exact() -> None:
    assert runtime.__all__ == PUBLIC_EXPORTS
    assert all(hasattr(runtime, symbol) for symbol in PUBLIC_EXPORTS)


def test_runtime_observation_commit_one_exposes_no_future_execution_api() -> None:
    assert all(not hasattr(runtime, symbol) for symbol in DEFERRED_SYMBOLS)


@pytest.mark.parametrize("invalid", (None, b"S08", 8, {}, (), object()))
def test_validate_runtime_observation_authority_rejects_wrong_input_type(
    invalid: object,
) -> None:
    with pytest.raises(TypeError):
        validate_runtime_observation_authority("S08", invalid)  # type: ignore[arg-type]


@pytest.mark.parametrize("invalid", (None, b"value", 1, {}, (), object()))
def test_validate_runtime_package_observation_rejects_wrong_input_type(
    invalid: object,
) -> None:
    with pytest.raises(TypeError):
        validate_runtime_package_observation(invalid)  # type: ignore[arg-type]


def test_runtime_observation_validation_error_carries_failure_code() -> None:
    error = RuntimeObservationValidationError(
        "binding failed",
        failure_code=A1FailureCode.BINDING_FAILURE,
    )
    assert isinstance(error, ValueError)
    assert str(error) == "binding failed"
    assert error.failure_code is A1FailureCode.BINDING_FAILURE
    with pytest.raises((AttributeError, FrozenInstanceError)):
        error.failure_code = A1FailureCode.VALUE_FAILURE  # type: ignore[misc]


def test_runtime_observation_validation_error_rejects_invalid_failure_code() -> None:
    with pytest.raises(TypeError):
        RuntimeObservationValidationError("bad", failure_code="bad")  # type: ignore[arg-type]


class _StringSubclass(str):
    pass


class _StatefulMessage:
    def __init__(self) -> None:
        self.state = ["mutable"]

    def __str__(self) -> str:
        return self.state[0]


@pytest.mark.parametrize(
    "invalid",
    (None, 1, ["mutable"], {"mutable": True}, _StringSubclass("bad"), _StatefulMessage()),
)
def test_runtime_observation_validation_error_requires_exact_string_message(
    invalid: object,
) -> None:
    with pytest.raises(TypeError):
        RuntimeObservationValidationError(
            invalid,  # type: ignore[arg-type]
            failure_code=A1FailureCode.BINDING_FAILURE,
        )


def test_runtime_observation_validation_error_has_deterministic_default_message() -> None:
    error = RuntimeObservationValidationError(
        failure_code=A1FailureCode.BINDING_FAILURE,
    )
    assert str(error) == A1FailureCode.BINDING_FAILURE.value
    assert error.failure_code is A1FailureCode.BINDING_FAILURE


def test_runtime_observation_authority_field_inventory_is_exact() -> None:
    assert tuple(field.name for field in fields(RuntimeObservationAuthority)) == (
        AUTHORITY_FIELDS
    )
    assert "package_root" not in AUTHORITY_FIELDS


def test_runtime_observation_authority_is_frozen_and_deeply_immutable() -> None:
    authority = _authority()
    assert is_dataclass(authority)
    assert type(authority.frozen_input_identities) is tuple
    assert type(authority.expected_inventory) is tuple
    with pytest.raises(FrozenInstanceError):
        authority.authenticated = False  # type: ignore[misc]


@pytest.mark.parametrize("field_name", ("authority_contract_version", "package_contract_version"))
@pytest.mark.parametrize("invalid", (True, False, 0, -1, 1.0, "1"))
def test_runtime_authority_versions_require_exact_positive_integers(
    field_name: str,
    invalid: object,
) -> None:
    with pytest.raises((TypeError, ValueError)):
        replace(_authority(), **{field_name: invalid})


class _IntegerSubclass(int):
    pass


@pytest.mark.parametrize("field_name", ("authority_contract_version", "package_contract_version"))
def test_runtime_authority_versions_reject_integer_subclasses(field_name: str) -> None:
    with pytest.raises((TypeError, ValueError)):
        replace(_authority(), **{field_name: _IntegerSubclass(1)})


def test_runtime_authority_accepts_exact_builtin_version_one() -> None:
    authority = _authority()
    assert authority.authority_contract_version == 1
    assert authority.package_contract_version == 1


IDENTITY_FIELDS = (
    "execution_identity",
    "scientific_run_identity",
    "implementation_identity",
    "package_instance_identity",
    "generation_provenance_identity",
    "package_contract_identity",
)


@pytest.mark.parametrize("field_name", IDENTITY_FIELDS)
@pytest.mark.parametrize(
    "invalid",
    (
        "0" * 64,
        "sha256:" + "A" * 64,
        "sha256:" + "0" * 63,
        "sha256:" + "0" * 65,
        "sha256:" + "g" * 64,
        "",
        " sha256:" + "0" * 64,
        7,
    ),
)
def test_runtime_authority_identity_fields_require_prefixed_sha256(
    field_name: str,
    invalid: object,
) -> None:
    with pytest.raises((TypeError, ValueError)):
        replace(_authority(), **{field_name: invalid})


def test_runtime_authority_identity_fields_remain_distinct_semantic_fields() -> None:
    authority = _authority()
    replacement = _authority(execution_identity=_identity("other"))
    assert replacement.execution_identity != authority.execution_identity
    for field_name in IDENTITY_FIELDS[1:]:
        assert getattr(replacement, field_name) == getattr(authority, field_name)


def test_frozen_input_identities_are_nonempty_unique_and_ordered() -> None:
    values = tuple(sorted((_identity("one"), _identity("two"))))
    assert _authority(frozen_input_identities=values).frozen_input_identities == values
    for invalid in ((), tuple(reversed(values)), (values[0], values[0])):
        with pytest.raises(ValueError):
            replace(_authority(), frozen_input_identities=invalid)


@pytest.mark.parametrize("invalid", (["sha256:" + "0" * 64], {"sha256:" + "0" * 64}, ("bad",)))
def test_frozen_input_identities_reject_mutable_or_invalid_values(
    invalid: object,
) -> None:
    with pytest.raises((TypeError, ValueError)):
        replace(_authority(), frozen_input_identities=invalid)


def test_operational_root_fingerprint_is_opaque_nonempty_utf8() -> None:
    value = "opaque/root/α"
    assert _authority(operational_root_fingerprint=value).operational_root_fingerprint == value


@pytest.mark.parametrize("invalid", ("", "\ud800", b"root", 1, None))
def test_operational_root_fingerprint_rejects_paths_and_invalid_strings(
    invalid: object,
) -> None:
    with pytest.raises((TypeError, ValueError)):
        replace(_authority(), operational_root_fingerprint=invalid)


def test_runtime_authority_expected_inventory_is_validated_against_registry() -> None:
    authority = _authority(expected_inventory=("a.txt", "nested/b.txt"))
    assert validate_runtime_observation_authority("S08", authority) is authority


@pytest.mark.parametrize(
    "inventory",
    (("b.txt", "a.txt"), ("a.txt", "a.txt"), ()),
)
def test_runtime_authority_inventory_rejects_duplicates_and_wrong_order(
    inventory: tuple[str, ...],
) -> None:
    with pytest.raises((ValueError, RuntimeObservationValidationError)):
        authority = replace(_authority(), expected_inventory=inventory)
        validate_runtime_observation_authority("S08", authority)


@pytest.mark.parametrize(
    "path",
    ("", "/a", "a/", "a//b", "a\\b", "a\x00b", ".", "..", "a/../b", "\ud800"),
)
def test_runtime_authority_inventory_rejects_invalid_paths(path: str) -> None:
    with pytest.raises((ValueError, RuntimeObservationValidationError)):
        authority = replace(_authority(), expected_inventory=(path,))
        validate_runtime_observation_authority("S08", authority)


@pytest.mark.parametrize("invalid", (False, 1, "true", object()))
def test_runtime_authority_requires_exact_authenticated_true(invalid: object) -> None:
    with pytest.raises((TypeError, ValueError)):
        replace(_authority(), authenticated=invalid)


def test_runtime_authority_entry_ordering_must_match_registry_contract() -> None:
    authority = _forge_authority(
        _authority(),
        entry_ordering=RuntimeEntryOrdering.DECLARED_INVENTORY,
    )
    with pytest.raises(RuntimeObservationValidationError) as error:
        validate_runtime_observation_authority("S08", authority)
    _assert_code(error, A1FailureCode.BINDING_FAILURE)


def test_validate_runtime_observation_authority_returns_same_valid_value() -> None:
    authority = _authority()
    assert validate_runtime_observation_authority("S08", authority) is authority


@pytest.mark.parametrize("source_id", ("UNKNOWN", "S01"))
def test_validate_runtime_observation_authority_rejects_unknown_or_nonruntime_source(
    source_id: str,
) -> None:
    with pytest.raises(RuntimeObservationValidationError) as error:
        validate_runtime_observation_authority(source_id, _authority())
    assert error.value.failure_code in {
        A1FailureCode.CONTRACT_UNAVAILABLE,
        A1FailureCode.BINDING_FAILURE,
    }


def test_validate_runtime_observation_authority_rejects_registry_binding_mismatch() -> None:
    authority = _forge_authority(_authority(), authority_contract_version=2)
    with pytest.raises(RuntimeObservationValidationError) as error:
        validate_runtime_observation_authority("S08", authority)
    _assert_code(error, A1FailureCode.BINDING_FAILURE)


def test_package_tree_entry_field_inventory_is_exact() -> None:
    assert tuple(field.name for field in fields(PackageTreeEntry)) == ENTRY_FIELDS


def test_package_tree_entry_is_frozen_and_contains_no_filesystem_handle() -> None:
    entry = _entry()
    assert is_dataclass(entry)
    assert type(entry.content_bytes) is bytes
    assert not hasattr(entry, "path")
    with pytest.raises(FrozenInstanceError):
        entry.relative_path = "other"  # type: ignore[misc]


@pytest.mark.parametrize(
    "path",
    (None, b"a", "", "/a", "a/", "a//b", "a\\b", "a\x00b", ".", "..", "a/../b", "\ud800"),
)
def test_package_tree_entry_rejects_noncanonical_relative_paths(path: object) -> None:
    with pytest.raises((TypeError, ValueError)):
        replace(_entry(), relative_path=path)


def test_package_tree_entry_preserves_valid_path_bytes_without_normalization() -> None:
    path = ".hidden/é.txt"
    assert replace(_entry(), relative_path=path).relative_path == path


def test_package_tree_entry_path_validation_consumes_runtime_path_contract() -> None:
    parameters = inspect.signature(runtime._require_canonical_path).parameters
    assert "path_contract" in parameters
    annotation = parameters["path_contract"].annotation
    assert annotation in {RuntimePathContract, "RuntimePathContract"}


def test_registry_path_validation_consumes_resolved_runtime_path_contract(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    source = get_source_contract("S08")
    contract = source.runtime_observation_contract
    assert contract is not None
    path_contract = RuntimePathContract()
    object.__setattr__(path_contract, "allow_hidden_if_declared", False)
    entry_contract = replace(contract.entry_contract, path_contract=path_contract)
    replacement_contract = replace(contract, entry_contract=entry_contract)
    replacement_source = replace(
        source,
        runtime_observation_contract=replacement_contract,
    )
    entry = _entry(".hidden/a.txt", b"a")
    observation = _observation(
        authority=_authority(expected_inventory=(".hidden/a.txt",)),
        entries=(entry,),
    )
    monkeypatch.setattr(runtime, "get_source_contract", lambda source_id: replacement_source)

    with pytest.raises(RuntimeObservationValidationError) as error:
        validate_runtime_package_observation(observation)
    _assert_code(error, A1FailureCode.SCHEMA_FAILURE)


@pytest.mark.parametrize("invalid", (True, False, -1, 1.0, "1", _IntegerSubclass(1)))
def test_package_tree_entry_requires_exact_nonnegative_byte_count(invalid: object) -> None:
    with pytest.raises((TypeError, ValueError)):
        replace(_entry(), byte_count=invalid)


@pytest.mark.parametrize("invalid", (bytearray(b"a"), memoryview(b"a"), "a", None))
def test_package_tree_entry_requires_exact_immutable_bytes(invalid: object) -> None:
    with pytest.raises((TypeError, ValueError)):
        replace(_entry(), content_bytes=invalid)


def test_package_tree_entry_rejects_byte_count_mismatch() -> None:
    with pytest.raises(ValueError):
        replace(_entry(), byte_count=2)


@pytest.mark.parametrize(
    "invalid",
    ("sha256:" + "0" * 64, "A" * 64, "0" * 63, "0" * 65, "g" * 64, b"0" * 64),
)
def test_package_tree_entry_requires_raw_lowercase_sha256(invalid: object) -> None:
    with pytest.raises((TypeError, ValueError)):
        replace(_entry(), sha256=invalid)


def test_package_tree_entry_recomputes_digest_from_content_bytes() -> None:
    with pytest.raises(ValueError):
        replace(_entry(), sha256="0" * 64)


def test_package_tree_entry_accepts_empty_bytes_with_correct_digest() -> None:
    entry = _entry(content=b"")
    assert entry.byte_count == 0
    assert entry.sha256 == hashlib.sha256(b"").hexdigest()


def test_runtime_package_observation_field_inventory_is_exact() -> None:
    assert tuple(field.name for field in fields(RuntimePackageObservation)) == OBSERVATION_FIELDS


def test_runtime_package_observation_is_frozen_and_deeply_immutable() -> None:
    observation = _observation()
    assert type(observation.entries) is tuple
    with pytest.raises(FrozenInstanceError):
        observation.source_id = "S09"  # type: ignore[misc]


@pytest.mark.parametrize(
    "changes",
    (
        {"source_id": b"S08"},
        {"runtime_contract_version": True},
        {"runtime_contract_version": 0},
        {"role": "BASELINE"},
        {"authority": object()},
        {"entries": []},
        {"entries": ()},
    ),
)
def test_runtime_package_observation_constructor_rejects_invalid_local_state(
    changes: dict[str, object],
) -> None:
    with pytest.raises((TypeError, ValueError)):
        replace(_observation(), **changes)


def test_runtime_package_observation_registry_binding_is_validator_owned() -> None:
    observation = replace(_observation(), role=RuntimeObservationRole.INDEPENDENT_RERUN)
    with pytest.raises(RuntimeObservationValidationError) as error:
        validate_runtime_package_observation(observation)
    _assert_code(error, A1FailureCode.BINDING_FAILURE)


def test_runtime_observation_requires_utf8_path_order_for_invocation_sources() -> None:
    entries = (_entry("b.txt", b"b"), _entry("a.txt", b"a"))
    authority = _authority(expected_inventory=("a.txt", "b.txt"))
    observation = _observation(authority=authority, entries=entries)
    with pytest.raises(RuntimeObservationValidationError) as error:
        validate_runtime_package_observation(observation)
    _assert_code(error, A1FailureCode.SCHEMA_FAILURE)


def test_runtime_observation_requires_declared_order_for_static_sources() -> None:
    contract = get_source_contract("S21").runtime_observation_contract
    assert contract is not None
    entries = tuple(_entry(path, path.encode("utf-8")) for path in contract.declared_inventory)
    authority = _authority("S21", expected_inventory=contract.declared_inventory)
    observation = _observation("S21", authority=authority, entries=entries)
    assert validate_runtime_package_observation(observation) is observation


def test_runtime_observation_never_reorders_entries() -> None:
    entries = (_entry("b.txt", b"b"), _entry("a.txt", b"a"))
    observation = _observation(
        authority=_authority(expected_inventory=("a.txt", "b.txt")),
        entries=entries,
    )
    with pytest.raises(RuntimeObservationValidationError):
        validate_runtime_package_observation(observation)
    assert observation.entries == entries


def test_runtime_observation_rejects_duplicate_entry_paths() -> None:
    with pytest.raises(ValueError):
        _observation(entries=(_entry("a.txt", b"a"), _entry("a.txt", b"a")))


@pytest.mark.parametrize(
    "entries",
    ((_entry("b.txt", b"b"),), (_entry("a.txt", b"a"), _entry("b.txt", b"b"))),
)
def test_runtime_observation_requires_exact_authority_inventory(
    entries: tuple[PackageTreeEntry, ...],
) -> None:
    observation = _observation(authority=_authority(expected_inventory=("a.txt",)), entries=entries)
    with pytest.raises(RuntimeObservationValidationError) as error:
        validate_runtime_package_observation(observation)
    _assert_code(error, A1FailureCode.CARDINALITY_FAILURE)


def test_runtime_observation_enforces_source_nested_path_policy() -> None:
    entry = _entry("nested/a.txt", b"a")
    contract = get_source_contract("S21").runtime_observation_contract
    assert contract is not None
    authority = _forge_authority(
        _authority("S21", expected_inventory=contract.declared_inventory),
        expected_inventory=("nested/a.txt",),
    )
    observation = _observation("S21", authority=authority, entries=(entry,))
    with pytest.raises(RuntimeObservationValidationError) as error:
        validate_runtime_package_observation(observation)
    _assert_code(error, A1FailureCode.SCHEMA_FAILURE)


@pytest.mark.parametrize("source_id", ("UNKNOWN", "S01"))
def test_runtime_observation_rejects_unknown_or_nonruntime_source(source_id: str) -> None:
    observation = replace(_observation(), source_id=source_id)
    with pytest.raises(RuntimeObservationValidationError):
        validate_runtime_package_observation(observation)


@pytest.mark.parametrize(
    "changes",
    (
        {"role": RuntimeObservationRole.INDEPENDENT_RERUN},
        {"runtime_contract_version": 2},
    ),
)
def test_runtime_observation_rejects_role_or_version_mismatch(
    changes: dict[str, object],
) -> None:
    with pytest.raises(RuntimeObservationValidationError) as error:
        validate_runtime_package_observation(replace(_observation(), **changes))
    _assert_code(error, A1FailureCode.BINDING_FAILURE)


def test_runtime_observation_requires_valid_authority_binding() -> None:
    authority = _forge_authority(_authority(), authority_contract_version=2)
    with pytest.raises(RuntimeObservationValidationError):
        validate_runtime_package_observation(_observation(authority=authority))


def test_runtime_observation_rejects_authority_from_another_source_contract() -> None:
    authority = _forge_authority(
        _authority("S09"),
        entry_ordering=RuntimeEntryOrdering.DECLARED_INVENTORY,
    )
    with pytest.raises(RuntimeObservationValidationError):
        validate_runtime_package_observation(_observation(authority=authority))


def test_runtime_observation_does_not_authenticate_or_mutate_authority() -> None:
    authority = _authority()
    observation = _observation(authority=authority)
    assert validate_runtime_package_observation(observation).authority is authority


def test_runtime_observation_exposes_only_derived_counts() -> None:
    entries = (_entry("a.txt", b"a"), _entry("b.txt", b"bb"))
    observation = _observation(
        authority=_authority(expected_inventory=("a.txt", "b.txt")),
        entries=entries,
    )
    assert observation.record_count == 2
    assert observation.total_byte_count == 3
    assert "record_count" not in OBSERVATION_FIELDS
    assert "total_byte_count" not in OBSERVATION_FIELDS


def test_runtime_observation_defines_no_identity_or_digest() -> None:
    observation = _observation()
    assert not hasattr(observation, "identity")
    assert not hasattr(observation, "observation_identity")
    assert not hasattr(observation, "digest")


def test_runtime_domain_values_have_deterministic_structural_equality() -> None:
    assert _authority() == _authority()
    assert _entry() == _entry()
    assert _observation() == _observation()


def test_runtime_observation_entry_order_affects_value_equality() -> None:
    first = _entry("a.txt", b"a")
    second = _entry("b.txt", b"b")
    authority = _authority(expected_inventory=("a.txt", "b.txt"))
    assert _observation(authority=authority, entries=(first, second)) != _observation(
        authority=authority,
        entries=(second, first),
    )


def test_runtime_observation_defines_no_package_equivalence_operator() -> None:
    assert not hasattr(RuntimePackageObservation, "equivalent")
    assert not hasattr(RuntimePackageObservation, "is_equivalent")


def test_runtime_observation_domain_has_no_filesystem_or_publication_dependency() -> None:
    imported_modules = {
        getattr(value, "__module__", "") for value in runtime.__dict__.values()
    }
    forbidden = {
        "src.research.analysis",
        "src.research.temporal_stability.source_authority",
        "src.research.temporal_stability.physical_schema_validation",
        "src.research.temporal_stability.logical_views",
    }
    assert imported_modules.isdisjoint(forbidden)


def test_runtime_observation_commit_one_excludes_future_phase_symbols() -> None:
    assert all(not hasattr(runtime, symbol) for symbol in DEFERRED_SYMBOLS)


def _builder():
    builder = runtime.build_runtime_package_observation
    assert callable(builder)
    return builder


def _write_runtime_tree(root: Path, contents: dict[str, bytes]) -> None:
    for relative_path, content in contents.items():
        destination = root / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(content)


def _build_runtime_tree(
    root: Path,
    contents: dict[str, bytes],
    *,
    source_id: str = "S08",
    authority: RuntimeObservationAuthority | None = None,
) -> RuntimePackageObservation:
    _write_runtime_tree(root, contents)
    resolved_authority = authority or _authority(
        source_id,
        expected_inventory=tuple(contents),
    )
    return _builder()(source_id, resolved_authority, root)


def _assert_runtime_failure(
    expected: A1FailureCode,
    operation,
) -> None:
    with pytest.raises(RuntimeObservationValidationError) as error:
        operation()
    assert error.value.failure_code is expected


def test_runtime_package_observation_builder_is_public() -> None:
    assert callable(runtime.build_runtime_package_observation)


def test_runtime_package_construction_commit_excludes_future_phase_symbols() -> None:
    assert all(not hasattr(runtime, symbol) for symbol in DEFERRED_SYMBOLS)


class _ArbitraryPathLike:
    def __fspath__(self) -> str:
        return "."


@pytest.mark.parametrize(
    "source_id,authority,root_factory",
    (
        (b"S08", None, lambda path: path),
        ("", None, lambda path: path),
        ("S08", object(), lambda path: path),
        ("S08", None, str),
        ("S08", None, lambda path: str(path).encode("utf-8")),
        ("S08", None, lambda path: _ArbitraryPathLike()),
        ("S08", None, lambda path: object()),
    ),
)
def test_build_runtime_package_observation_rejects_wrong_input_types(
    tmp_path: Path,
    source_id: object,
    authority: object | None,
    root_factory,
) -> None:
    builder = _builder()
    resolved_authority = authority if authority is not None else _authority()
    root = root_factory(tmp_path)
    with pytest.raises(TypeError):
        builder(source_id, resolved_authority, root)


def test_build_runtime_package_observation_constructs_exact_immutable_snapshot(
    tmp_path: Path,
) -> None:
    contents = {"a.txt": b"alpha", "nested/b.bin": b"\x00\xff"}
    authority = _authority(expected_inventory=tuple(contents))
    observation = _build_runtime_tree(tmp_path, contents, authority=authority)
    assert type(observation) is RuntimePackageObservation
    assert observation.source_id == "S08"
    assert observation.authority is authority
    assert tuple(entry.relative_path for entry in observation.entries) == tuple(contents)
    assert tuple(entry.content_bytes for entry in observation.entries) == tuple(contents.values())
    assert tuple(entry.byte_count for entry in observation.entries) == (5, 2)
    assert tuple(entry.sha256 for entry in observation.entries) == tuple(
        hashlib.sha256(content).hexdigest() for content in contents.values()
    )
    assert validate_runtime_package_observation(observation) is observation
    assert not hasattr(observation, "package_root")


def test_runtime_package_builder_accepts_declared_empty_file(tmp_path: Path) -> None:
    observation = _build_runtime_tree(tmp_path, {"empty.bin": b""})
    entry = observation.entries[0]
    assert entry.byte_count == 0
    assert entry.content_bytes == b""
    assert entry.sha256 == hashlib.sha256(b"").hexdigest()


def test_runtime_package_builder_uses_authority_utf8_order(tmp_path: Path) -> None:
    ordered = tuple(sorted(("z.txt", "ä.txt", "a.txt"), key=lambda value: value.encode("utf-8")))
    for path in reversed(ordered):
        _write_runtime_tree(tmp_path, {path: path.encode("utf-8")})
    observation = _builder()("S08", _authority(expected_inventory=ordered), tmp_path)
    assert tuple(entry.relative_path for entry in observation.entries) == ordered


def test_runtime_package_builder_constructs_generic_s21_observation(tmp_path: Path) -> None:
    contract = get_source_contract("S21").runtime_observation_contract
    assert contract is not None
    contents = {path: path.encode("utf-8") for path in reversed(contract.declared_inventory)}
    _write_runtime_tree(tmp_path, contents)
    observation = _builder()(
        "S21",
        _authority("S21", expected_inventory=contract.declared_inventory),
        tmp_path,
    )
    assert observation.role is RuntimeObservationRole.FUTURE_TEMPORAL_PACKAGE
    assert tuple(entry.relative_path for entry in observation.entries) == contract.declared_inventory
    assert observation.record_count == 14
    assert observation.entries[-1].relative_path == "manifest.json"
    assert observation.entries[-1].content_bytes == b"manifest.json"


@pytest.mark.parametrize(
    "mutation",
    ("missing_file", "extra_file", "hidden_file", "nested_file", "empty_directory", "nonempty_directory"),
)
def test_runtime_package_builder_rejects_inventory_mismatch(
    tmp_path: Path,
    mutation: str,
) -> None:
    builder = _builder()
    authority = _authority(expected_inventory=("a.txt",))
    if mutation != "missing_file":
        _write_runtime_tree(tmp_path, {"a.txt": b"a"})
    if mutation == "extra_file":
        _write_runtime_tree(tmp_path, {"extra.txt": b"x"})
    elif mutation == "hidden_file":
        _write_runtime_tree(tmp_path, {".extra": b"x"})
    elif mutation == "nested_file":
        _write_runtime_tree(tmp_path, {"extra/x.txt": b"x"})
    elif mutation == "empty_directory":
        (tmp_path / "extra").mkdir()
    elif mutation == "nonempty_directory":
        _write_runtime_tree(tmp_path, {"extra/x.txt": b"x"})
    _assert_runtime_failure(
        A1FailureCode.CARDINALITY_FAILURE,
        lambda: builder("S08", authority, tmp_path),
    )


def test_runtime_package_builder_allows_only_required_parent_directories(tmp_path: Path) -> None:
    observation = _build_runtime_tree(tmp_path, {"nested/deep/a.txt": b"a"})
    assert tuple(entry.relative_path for entry in observation.entries) == ("nested/deep/a.txt",)
    assert all(type(entry) is PackageTreeEntry for entry in observation.entries)


def test_runtime_package_builder_rejects_undeclared_sibling_directory(tmp_path: Path) -> None:
    builder = _builder()
    _write_runtime_tree(tmp_path, {"nested/a.txt": b"a"})
    (tmp_path / "sibling").mkdir()
    _assert_runtime_failure(
        A1FailureCode.CARDINALITY_FAILURE,
        lambda: builder("S08", _authority(expected_inventory=("nested/a.txt",)), tmp_path),
    )


def test_runtime_package_builder_rejects_nested_directory_for_static_top_level_source(
    tmp_path: Path,
) -> None:
    builder = _builder()
    contract = get_source_contract("S21").runtime_observation_contract
    assert contract is not None
    _write_runtime_tree(tmp_path, {path: b"x" for path in contract.declared_inventory})
    (tmp_path / "nested").mkdir()
    _assert_runtime_failure(
        A1FailureCode.CARDINALITY_FAILURE,
        lambda: builder(
            "S21",
            _authority("S21", expected_inventory=contract.declared_inventory),
            tmp_path,
        ),
    )


@pytest.mark.parametrize("declared", (".hidden", ".hidden/a.txt"))
def test_runtime_package_builder_accepts_declared_hidden_evidence(
    tmp_path: Path,
    declared: str,
) -> None:
    observation = _build_runtime_tree(tmp_path, {declared: b"hidden"})
    assert observation.entries[0].relative_path == declared


@pytest.mark.parametrize("hidden", (".extra", ".extra/a.txt"))
def test_runtime_package_builder_rejects_undeclared_hidden_evidence(
    tmp_path: Path,
    hidden: str,
) -> None:
    builder = _builder()
    _write_runtime_tree(tmp_path, {"a.txt": b"a", hidden: b"hidden"})
    _assert_runtime_failure(
        A1FailureCode.CARDINALITY_FAILURE,
        lambda: builder("S08", _authority(), tmp_path),
    )


@pytest.mark.parametrize("root_kind", ("missing", "file"))
def test_runtime_package_builder_rejects_missing_or_nondirectory_root(
    tmp_path: Path,
    root_kind: str,
) -> None:
    builder = _builder()
    root = tmp_path / "root"
    if root_kind == "file":
        root.write_bytes(b"file")
    _assert_runtime_failure(
        A1FailureCode.UNSUPPORTED_EVIDENCE,
        lambda: builder("S08", _authority(), root),
    )


def test_runtime_package_builder_rejects_root_symlink(tmp_path: Path) -> None:
    builder = _builder()
    target = tmp_path / "target"
    target.mkdir()
    _write_runtime_tree(target, {"a.txt": b"a"})
    link = tmp_path / "link"
    link.symlink_to(target, target_is_directory=True)
    _assert_runtime_failure(
        A1FailureCode.UNSUPPORTED_EVIDENCE,
        lambda: builder("S08", _authority(), link),
    )


@pytest.mark.parametrize("field_name,invalid", (("device_identifier", True), ("file_identifier", None), ("mtime_ns", "1")))
def test_runtime_package_builder_requires_exact_root_metadata(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    field_name: str,
    invalid: object,
) -> None:
    builder = _builder()
    _write_runtime_tree(tmp_path, {"a.txt": b"a"})
    original = runtime._snapshot_root_metadata

    def invalid_snapshot(path: Path):
        return replace(original(path), **{field_name: invalid})

    monkeypatch.setattr(runtime, "_snapshot_root_metadata", invalid_snapshot)
    _assert_runtime_failure(
        A1FailureCode.UNSUPPORTED_EVIDENCE,
        lambda: builder("S08", _authority(), tmp_path),
    )


@pytest.mark.parametrize("entry_kind", ("symlink", "directory", "fifo", "socket"))
def test_runtime_package_builder_rejects_nonregular_declared_entry(
    tmp_path: Path,
    entry_kind: str,
) -> None:
    builder = _builder()
    root = tmp_path
    declared = root / "a.txt"
    cleanup_socket = None
    cleanup_directory = None
    try:
        if entry_kind == "symlink":
            target = root / "target"
            target.write_bytes(b"a")
            declared.symlink_to(target)
        elif entry_kind == "directory":
            declared.mkdir()
        elif entry_kind == "fifo":
            os.mkfifo(declared)
        else:
            cleanup_directory = tempfile.TemporaryDirectory(
                dir="/tmp",
                prefix="mde-",
            )
            root = Path(cleanup_directory.name)
            declared = root / "s"
            assert len(os.fsencode(declared)) < 100
            cleanup_socket = socket.socket(socket.AF_UNIX)
            cleanup_socket.bind(str(declared))
        _assert_runtime_failure(
            A1FailureCode.UNSUPPORTED_EVIDENCE,
            lambda: builder(
                "S08",
                _authority(expected_inventory=(declared.name,)),
                root,
            ),
        )
    finally:
        if cleanup_socket is not None:
            cleanup_socket.close()
        if cleanup_directory is not None:
            if declared.exists() or declared.is_symlink():
                declared.unlink()
            cleanup_directory.cleanup()


def test_runtime_package_builder_rejects_required_parent_prefix_nondirectory(
    tmp_path: Path,
) -> None:
    builder = _builder()
    (tmp_path / "nested").write_bytes(b"not-a-directory")
    _assert_runtime_failure(
        A1FailureCode.UNSUPPORTED_EVIDENCE,
        lambda: builder(
            "S08",
            _authority(expected_inventory=("nested/file.txt",)),
            tmp_path,
        ),
    )


def test_runtime_package_builder_rejects_absent_required_parent_directory(
    tmp_path: Path,
) -> None:
    builder = _builder()
    _assert_runtime_failure(
        A1FailureCode.CARDINALITY_FAILURE,
        lambda: builder(
            "S08",
            _authority(expected_inventory=("nested/file.txt",)),
            tmp_path,
        ),
    )


@pytest.mark.parametrize("file_type", (stat.S_IFBLK, stat.S_IFCHR, 0))
def test_runtime_package_builder_rejects_simulated_unsupported_file_types(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    file_type: int,
) -> None:
    builder = _builder()
    _write_runtime_tree(tmp_path, {"a.txt": b"a"})
    original = runtime._classify_entry

    def classified(entry):
        result = original(entry)
        return replace(result, file_type=file_type)

    monkeypatch.setattr(runtime, "_classify_entry", classified)
    _assert_runtime_failure(
        A1FailureCode.UNSUPPORTED_EVIDENCE,
        lambda: builder("S08", _authority(), tmp_path),
    )


@pytest.mark.parametrize(
    "field_name,invalid",
    (("device_identifier", None), ("file_identifier", True), ("size", -1), ("mtime_ns", 1.0)),
)
def test_runtime_package_builder_requires_exact_file_metadata(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    field_name: str,
    invalid: object,
) -> None:
    builder = _builder()
    _write_runtime_tree(tmp_path, {"a.txt": b"a"})
    original = runtime._read_file_evidence

    def invalid_evidence(path: Path):
        evidence = original(path)
        return replace(evidence, metadata=replace(evidence.metadata, **{field_name: invalid}))

    monkeypatch.setattr(runtime, "_read_file_evidence", invalid_evidence)
    _assert_runtime_failure(
        A1FailureCode.UNSUPPORTED_EVIDENCE,
        lambda: builder("S08", _authority(), tmp_path),
    )


@pytest.mark.parametrize("mutation", ("post_metadata", "descriptor_metadata", "size"))
def test_runtime_package_builder_rejects_read_evidence_inconsistency(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mutation: str,
) -> None:
    builder = _builder()
    _write_runtime_tree(tmp_path, {"a.txt": b"a"})
    original = runtime._read_file_evidence

    def inconsistent(path: Path):
        evidence = original(path)
        if mutation == "post_metadata":
            return replace(evidence, post_metadata=replace(evidence.post_metadata, mtime_ns=evidence.post_metadata.mtime_ns + 1))
        if mutation == "descriptor_metadata":
            return replace(evidence, descriptor_metadata=replace(evidence.descriptor_metadata, file_identifier=evidence.descriptor_metadata.file_identifier + 1))
        return replace(evidence, content_bytes=evidence.content_bytes + b"x")

    monkeypatch.setattr(runtime, "_read_file_evidence", inconsistent)
    _assert_runtime_failure(
        A1FailureCode.UNSUPPORTED_EVIDENCE,
        lambda: builder("S08", _authority(), tmp_path),
    )


def test_runtime_package_builder_performs_exactly_two_tree_passes(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    builder = _builder()
    _write_runtime_tree(tmp_path, {"a.txt": b"a"})
    original = runtime._acquire_tree_pass
    calls = 0

    def counted(*args, **kwargs):
        nonlocal calls
        calls += 1
        return original(*args, **kwargs)

    monkeypatch.setattr(runtime, "_acquire_tree_pass", counted)
    builder("S08", _authority(), tmp_path)
    assert calls == 2


def test_runtime_package_builder_reads_each_file_exactly_twice(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    builder = _builder()
    _write_runtime_tree(tmp_path, {"a.txt": b"a", "b.txt": b"b"})
    original = runtime._read_file_evidence
    calls: list[str] = []

    def counted(path: Path):
        calls.append(path.name)
        return original(path)

    monkeypatch.setattr(runtime, "_read_file_evidence", counted)
    builder("S08", _authority(expected_inventory=("a.txt", "b.txt")), tmp_path)
    assert calls == ["a.txt", "b.txt", "a.txt", "b.txt"]


@pytest.mark.parametrize("mutation", ("add_file", "remove_file", "add_directory", "remove_directory"))
def test_runtime_package_builder_rejects_inventory_change_between_passes(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mutation: str,
) -> None:
    builder = _builder()
    _write_runtime_tree(tmp_path, {"nested/a.txt": b"a"})
    original = runtime._acquire_tree_pass
    calls = 0

    def mutate_between(*args, **kwargs):
        nonlocal calls
        result = original(*args, **kwargs)
        calls += 1
        if calls == 1:
            if mutation == "add_file":
                (tmp_path / "extra.txt").write_bytes(b"x")
            elif mutation == "remove_file":
                (tmp_path / "nested/a.txt").unlink()
            elif mutation == "add_directory":
                (tmp_path / "extra").mkdir()
            else:
                (tmp_path / "nested/a.txt").unlink()
                (tmp_path / "nested").rmdir()
        return result

    monkeypatch.setattr(runtime, "_acquire_tree_pass", mutate_between)
    _assert_runtime_failure(
        A1FailureCode.UNSUPPORTED_EVIDENCE,
        lambda: builder("S08", _authority(expected_inventory=("nested/a.txt",)), tmp_path),
    )


@pytest.mark.parametrize("second_bytes", (b"b", b"longer"))
def test_runtime_package_builder_rejects_byte_change_between_passes(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    second_bytes: bytes,
) -> None:
    builder = _builder()
    _write_runtime_tree(tmp_path, {"a.txt": b"a"})
    original = runtime._read_file_evidence
    calls = 0

    def changed(path: Path):
        nonlocal calls
        evidence = original(path)
        calls += 1
        return evidence if calls == 1 else replace(evidence, content_bytes=second_bytes)

    monkeypatch.setattr(runtime, "_read_file_evidence", changed)
    _assert_runtime_failure(
        A1FailureCode.UNSUPPORTED_EVIDENCE,
        lambda: builder("S08", _authority(), tmp_path),
    )


@pytest.mark.parametrize("field_name", ("file_type", "device_identifier", "file_identifier", "size", "mtime_ns"))
def test_runtime_package_builder_rejects_file_metadata_change_between_passes(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    field_name: str,
) -> None:
    builder = _builder()
    _write_runtime_tree(tmp_path, {"a.txt": b"a"})
    original = runtime._read_file_evidence
    calls = 0

    def changed(path: Path):
        nonlocal calls
        evidence = original(path)
        calls += 1
        if calls == 1:
            return evidence
        metadata = evidence.metadata
        return replace(evidence, metadata=replace(metadata, **{field_name: getattr(metadata, field_name) + 1}))

    monkeypatch.setattr(runtime, "_read_file_evidence", changed)
    _assert_runtime_failure(
        A1FailureCode.UNSUPPORTED_EVIDENCE,
        lambda: builder("S08", _authority(), tmp_path),
    )


def test_runtime_package_builder_captures_exactly_two_root_snapshots(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    builder = _builder()
    _write_runtime_tree(tmp_path, {"a.txt": b"a"})
    original = runtime._snapshot_root_metadata
    calls = 0

    def counted(path: Path):
        nonlocal calls
        calls += 1
        return original(path)

    monkeypatch.setattr(runtime, "_snapshot_root_metadata", counted)
    builder("S08", _authority(), tmp_path)
    assert calls == 2


def test_runtime_package_builder_rejects_root_change_before_second_pass(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    builder = _builder()
    _write_runtime_tree(tmp_path, {"a.txt": b"a"})
    original = runtime._snapshot_root_metadata
    calls = 0

    def changed(path: Path):
        nonlocal calls
        metadata = original(path)
        calls += 1
        return metadata if calls == 1 else replace(metadata, mtime_ns=metadata.mtime_ns + 1)

    monkeypatch.setattr(runtime, "_snapshot_root_metadata", changed)
    _assert_runtime_failure(
        A1FailureCode.UNSUPPORTED_EVIDENCE,
        lambda: builder("S08", _authority(), tmp_path),
    )


@pytest.mark.parametrize("failure", (PermissionError("denied"), FileNotFoundError("gone"), OSError("unsupported")))
def test_runtime_package_builder_translates_filesystem_acquisition_failures(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    failure: OSError,
) -> None:
    builder = _builder()
    _write_runtime_tree(tmp_path, {"a.txt": b"a"})
    monkeypatch.setattr(runtime, "_acquire_tree_pass", lambda *args, **kwargs: (_ for _ in ()).throw(failure))
    _assert_runtime_failure(
        A1FailureCode.UNSUPPORTED_EVIDENCE,
        lambda: builder("S08", _authority(), tmp_path),
    )


def test_runtime_package_builder_does_not_rewrite_programming_errors(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    builder = _builder()
    _write_runtime_tree(tmp_path, {"a.txt": b"a"})
    monkeypatch.setattr(runtime, "_acquire_tree_pass", lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError("bug")))
    with pytest.raises(AssertionError, match="bug"):
        builder("S08", _authority(), tmp_path)


def test_runtime_package_builder_does_not_require_o_nofollow_semantic_mode(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    builder = _builder()
    _write_runtime_tree(tmp_path, {"a.txt": b"a"})
    monkeypatch.delattr(runtime.os, "O_NOFOLLOW", raising=False)
    assert builder("S08", _authority(), tmp_path).record_count == 1


def test_runtime_package_builder_preserves_upstream_operational_fingerprint(
    tmp_path: Path,
) -> None:
    builder = _builder()
    _write_runtime_tree(tmp_path, {"a.txt": b"a"})
    first = _authority(operational_root_fingerprint="opaque-one")
    second = _authority(operational_root_fingerprint="opaque-two")
    first_observation = builder("S08", first, tmp_path)
    second_observation = builder("S08", second, tmp_path)
    assert first_observation.authority is first
    assert second_observation.authority is second
    assert first_observation.authority.operational_root_fingerprint == "opaque-one"
    assert second_observation.authority.operational_root_fingerprint == "opaque-two"


def test_runtime_package_builder_does_not_expose_operational_root(tmp_path: Path) -> None:
    observation = _build_runtime_tree(tmp_path, {"a.txt": b"a"})
    for name in ("package_root", "root_path", "resolved_root", "filesystem_metadata"):
        assert not hasattr(observation, name)
    assert all(not isinstance(value, Path) for value in observation.__dict__.values())


def test_runtime_package_builder_consumes_resolved_runtime_contract(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    builder = _builder()
    source = get_source_contract("S08")
    contract = source.runtime_observation_contract
    assert contract is not None
    replacement = replace(contract, role=RuntimeObservationRole.INDEPENDENT_RERUN)
    monkeypatch.setattr(runtime, "get_source_contract", lambda source_id: replace(source, runtime_observation_contract=replacement))
    _write_runtime_tree(tmp_path, {"a.txt": b"a"})
    observation = builder("S08", _authority(), tmp_path)
    assert observation.role is RuntimeObservationRole.INDEPENDENT_RERUN


@pytest.mark.parametrize("policy_name", ("mutation_policy", "filesystem_evidence_policy"))
def test_runtime_package_builder_rejects_unsupported_registry_policy(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    policy_name: str,
) -> None:
    builder = _builder()
    source = get_source_contract("S08")
    contract = source.runtime_observation_contract
    assert contract is not None
    replacement = replace(contract)
    object.__setattr__(replacement, policy_name, object())
    monkeypatch.setattr(runtime, "get_source_contract", lambda source_id: replace(source, runtime_observation_contract=replacement))
    _write_runtime_tree(tmp_path, {"a.txt": b"a"})
    _assert_runtime_failure(
        A1FailureCode.SCHEMA_FAILURE,
        lambda: builder("S08", _authority(), tmp_path),
    )


def _runtime_contract_copy():
    contract = get_source_contract("S08").runtime_observation_contract
    assert contract is not None
    return replace(contract)


def _set_frozen(value, field_name: str, replacement):
    object.__setattr__(value, field_name, replacement)
    return value


def _contract_with_nested_mutation(
    contract: RuntimeObservationContract,
    family: str,
    field_name: str,
    replacement,
):
    result = replace(contract)
    if family == "runtime":
        return _set_frozen(result, field_name, replacement)
    nested = replace(getattr(contract, family))
    if family == "entry_contract" and field_name.startswith("path_contract."):
        path_contract = replace(contract.entry_contract.path_contract)
        _set_frozen(path_contract, field_name.removeprefix("path_contract."), replacement)
        _set_frozen(nested, "path_contract", path_contract)
    else:
        _set_frozen(nested, field_name, replacement)
    return _set_frozen(result, family, nested)


def _assert_registry_schema_failure_before_filesystem(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    malformed_contract,
) -> None:
    authority = _authority()
    source = replace(get_source_contract("S08"))
    object.__setattr__(source, "runtime_observation_contract", malformed_contract)
    monkeypatch.setattr(runtime, "get_source_contract", lambda source_id: source)
    filesystem_entered = False

    def forbidden_filesystem_access(path: Path):
        nonlocal filesystem_entered
        filesystem_entered = True
        raise AssertionError("filesystem acquisition must not begin")

    monkeypatch.setattr(runtime, "_snapshot_root_metadata", forbidden_filesystem_access)
    with pytest.raises(RuntimeObservationValidationError) as error:
        _builder()("S08", authority, tmp_path)
    _assert_code(error, A1FailureCode.SCHEMA_FAILURE)
    assert filesystem_entered is False


def test_runtime_package_builder_registry_policy_rejects_invalid_runtime_contract_type(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_registry_schema_failure_before_filesystem(tmp_path, monkeypatch, object())


@pytest.mark.parametrize(
    "field_name,invalid",
    (
        ("entry_contract", object()),
        ("authority_requirement", object()),
        ("mutation_evidence_contract", object()),
        ("filesystem_evidence_policy", object()),
        ("pair_contract", object()),
    ),
)
def test_runtime_package_builder_registry_policy_rejects_invalid_nested_contract_type(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    field_name: str,
    invalid: object,
) -> None:
    contract = _set_frozen(_runtime_contract_copy(), field_name, invalid)
    _assert_registry_schema_failure_before_filesystem(tmp_path, monkeypatch, contract)


def test_runtime_package_builder_registry_policy_rejects_invalid_nested_path_contract_type(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    contract = _runtime_contract_copy()
    entry_contract = _set_frozen(replace(contract.entry_contract), "path_contract", object())
    _set_frozen(contract, "entry_contract", entry_contract)
    _assert_registry_schema_failure_before_filesystem(tmp_path, monkeypatch, contract)


@pytest.mark.parametrize(
    "field_name,invalid",
    (
        ("contract_version", 2),
        ("field_order", ("relative_path", "byte_count", "sha256")),
        ("comparison_fields", ("content_bytes", "sha256", "byte_count", "relative_path")),
        ("byte_policy", object()),
        ("persisted", True),
        ("relative_path_type", "UNSUPPORTED"),
        ("byte_count_type", "UNSUPPORTED"),
        ("sha256_type", "UNSUPPORTED"),
        ("sha256_grammar", "UNSUPPORTED"),
        ("content_bytes_type", "UNSUPPORTED"),
    ),
)
def test_runtime_package_builder_registry_policy_rejects_unsupported_entry_contract_metadata(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    field_name: str,
    invalid: object,
) -> None:
    contract = _contract_with_nested_mutation(
        _runtime_contract_copy(),
        "entry_contract",
        field_name,
        invalid,
    )
    _assert_registry_schema_failure_before_filesystem(tmp_path, monkeypatch, contract)


@pytest.mark.parametrize(
    "field_name,invalid",
    (
        ("separator", "::"),
        ("case_sensitive", False),
        ("unicode_normalization", "NFC"),
        ("allow_absolute", True),
        ("allow_empty", True),
        ("allow_nul", True),
        ("allow_backslash", True),
        ("allow_leading_separator", True),
        ("allow_trailing_separator", True),
        ("allow_repeated_separator", True),
        ("allow_dot_component", True),
        ("allow_dotdot_component", True),
        ("allow_hidden_if_declared", False),
        ("allow_nested_if_declared", False),
        ("normalize_or_repair", True),
    ),
)
def test_runtime_package_builder_registry_policy_rejects_unsupported_nested_path_contract(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    field_name: str,
    invalid: object,
) -> None:
    contract = _contract_with_nested_mutation(
        _runtime_contract_copy(),
        "entry_contract",
        f"path_contract.{field_name}",
        invalid,
    )
    _assert_registry_schema_failure_before_filesystem(tmp_path, monkeypatch, contract)


@pytest.mark.parametrize(
    ("field_name", "invalid"),
    (
        ("allow_hidden_if_declared", 1),
        ("allow_absolute", 0),
        ("allow_nested_if_declared", _IntegerSubclass(1)),
        ("allow_empty", _IntegerSubclass(0)),
    ),
)
def test_runtime_package_builder_rejects_nonboolean_path_policy_carriers(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    field_name: str,
    invalid: object,
) -> None:
    contract = _contract_with_nested_mutation(
        _runtime_contract_copy(),
        "entry_contract",
        f"path_contract.{field_name}",
        invalid,
    )
    _assert_registry_schema_failure_before_filesystem(tmp_path, monkeypatch, contract)


@pytest.mark.parametrize(
    "field_name,mutation",
    (
        ("required_steps", "missing"),
        ("required_steps", "extra"),
        ("required_steps", "reordered"),
        ("file_metadata_fields", "missing"),
        ("file_metadata_fields", "extra"),
        ("file_metadata_fields", "duplicate"),
        ("root_metadata_fields", "missing"),
        ("root_metadata_fields", "extra"),
        ("root_metadata_fields", "duplicate"),
    ),
)
def test_runtime_package_builder_registry_policy_rejects_unsupported_mutation_evidence_contract(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    field_name: str,
    mutation: str,
) -> None:
    contract = _runtime_contract_copy()
    original = getattr(contract.mutation_evidence_contract, field_name)
    if mutation == "missing":
        invalid = original[:-1]
    elif mutation == "extra":
        invalid = original + ("unsupported",)
    elif mutation == "reordered":
        invalid = tuple(reversed(original))
    else:
        invalid = original + (original[0],)
    malformed = _contract_with_nested_mutation(
        contract,
        "mutation_evidence_contract",
        field_name,
        invalid,
    )
    _assert_registry_schema_failure_before_filesystem(tmp_path, monkeypatch, malformed)


@pytest.mark.parametrize(
    "mutation",
    ("missing", "extra", "reordered", "duplicate"),
)
def test_runtime_package_builder_registry_policy_rejects_unsupported_filesystem_evidence_policy(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mutation: str,
) -> None:
    contract = _runtime_contract_copy()
    original = contract.filesystem_evidence_policy.rejected_evidence
    if mutation == "missing":
        invalid = original[:-1]
    elif mutation == "extra":
        invalid = original + ("unsupported",)
    elif mutation == "reordered":
        invalid = tuple(reversed(original))
    else:
        invalid = original + (original[0],)
    malformed = _contract_with_nested_mutation(
        contract,
        "filesystem_evidence_policy",
        "rejected_evidence",
        invalid,
    )
    _assert_registry_schema_failure_before_filesystem(tmp_path, monkeypatch, malformed)


@pytest.mark.parametrize(
    "family,field_name,invalid",
    (
        ("runtime", "runtime_contract_version", 2),
        ("authority_requirement", "authority_contract_version", 2),
        ("runtime", "ordering", object()),
        ("runtime", "declared_inventory", ("a.txt",)),
        ("runtime", "expected_cardinality", 1),
        ("runtime", "manifest_path", "manifest.json"),
        ("runtime", "prohibited_paths", ("a.txt",)),
        ("runtime", "allow_nested_declared_paths", False),
        ("runtime", "pair_contract", None),
    ),
)
def test_runtime_package_builder_registry_policy_rejects_internally_inconsistent_runtime_contract(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    family: str,
    field_name: str,
    invalid: object,
) -> None:
    malformed = _contract_with_nested_mutation(
        _runtime_contract_copy(),
        family,
        field_name,
        invalid,
    )
    _assert_registry_schema_failure_before_filesystem(tmp_path, monkeypatch, malformed)


@pytest.mark.parametrize("source_id", ("S08", "S09", "S21"))
def test_supported_runtime_version_capability_matrix_accepts_registry_contract(
    source_id: str,
) -> None:
    contract = get_source_contract(source_id).runtime_observation_contract
    assert contract is not None
    assert (
        contract.runtime_contract_version
        == SUPPORTED_RUNTIME_VERSION_BY_ROLE[contract.role]
    )
    authority = _authority(
        source_id,
        expected_inventory=contract.declared_inventory or ("a.txt",),
    )

    assert validate_runtime_observation_authority(source_id, authority) is authority
    observation = _matching_observation_for_runtime_contract(source_id, contract)
    assert validate_runtime_package_observation(observation) is observation


@pytest.mark.parametrize("source_id", ("S08", "S09"))
def test_supported_runtime_version_builder_preserves_invocation_version_one(
    tmp_path: Path,
    source_id: str,
) -> None:
    _write_runtime_tree(tmp_path, {"a.txt": b"a"})

    observation = _builder()(source_id, _authority(source_id), tmp_path)

    assert observation.runtime_contract_version == 1


def test_supported_runtime_version_builder_accepts_s21_version_two_without_provenance_upgrade(
    tmp_path: Path,
) -> None:
    contract = get_source_contract("S21").runtime_observation_contract
    assert contract is not None
    _write_runtime_tree(
        tmp_path,
        {path: path.encode("utf-8") for path in contract.declared_inventory},
    )
    authority = _authority(
        "S21",
        expected_inventory=contract.declared_inventory,
    )
    assert authority.package_contract_identity == (
        contract.future_package_contract_authority.contract_identity
    )

    observation = _builder()("S21", authority, tmp_path)

    assert observation.runtime_contract_version == 2
    assert validate_runtime_package_observation(observation) is observation


UNSUPPORTED_RUNTIME_VERSION_CASES = (
    ("S08", 2),
    ("S09", 2),
    ("S21", 1),
    ("S21", 3),
    ("S21", 99),
)


@pytest.mark.parametrize(
    "source_id,unsupported_version",
    UNSUPPORTED_RUNTIME_VERSION_CASES,
)
def test_runtime_version_capability_authority_validator_rejects_unsupported_pair(
    monkeypatch: pytest.MonkeyPatch,
    source_id: str,
    unsupported_version: int,
) -> None:
    contract = _inject_runtime_contract(
        monkeypatch,
        source_id,
        runtime_contract_version=unsupported_version,
    )
    authority = _authority(
        source_id,
        expected_inventory=contract.declared_inventory or ("a.txt",),
    )

    with pytest.raises(RuntimeObservationValidationError) as error:
        validate_runtime_observation_authority(source_id, authority)

    _assert_code(error, A1FailureCode.SCHEMA_FAILURE)
    assert str(error.value) == "unsupported runtime observation contract metadata"


@pytest.mark.parametrize(
    "source_id,unsupported_version",
    UNSUPPORTED_RUNTIME_VERSION_CASES,
)
def test_runtime_version_capability_observation_validator_rejects_matching_unsupported_registry(
    monkeypatch: pytest.MonkeyPatch,
    source_id: str,
    unsupported_version: int,
) -> None:
    contract = _inject_runtime_contract(
        monkeypatch,
        source_id,
        runtime_contract_version=unsupported_version,
    )
    observation = _matching_observation_for_runtime_contract(source_id, contract)

    with pytest.raises(RuntimeObservationValidationError) as error:
        validate_runtime_package_observation(observation)

    _assert_code(error, A1FailureCode.SCHEMA_FAILURE)
    assert str(error.value) == "unsupported runtime observation contract metadata"


@pytest.mark.parametrize(
    "source_id,unsupported_version",
    UNSUPPORTED_RUNTIME_VERSION_CASES,
)
def test_runtime_version_capability_builder_rejects_before_filesystem(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    source_id: str,
    unsupported_version: int,
) -> None:
    contract = _inject_runtime_contract(
        monkeypatch,
        source_id,
        runtime_contract_version=unsupported_version,
    )
    filesystem_entered = False

    def forbidden_filesystem_access(path: Path):
        nonlocal filesystem_entered
        filesystem_entered = True
        raise AssertionError("filesystem acquisition must not begin")

    monkeypatch.setattr(runtime, "_snapshot_root_metadata", forbidden_filesystem_access)
    authority = _authority(
        source_id,
        expected_inventory=contract.declared_inventory or ("a.txt",),
    )

    with pytest.raises(RuntimeObservationValidationError) as error:
        _builder()(source_id, authority, tmp_path)

    _assert_code(error, A1FailureCode.SCHEMA_FAILURE)
    assert str(error.value) == "unsupported runtime observation contract metadata"
    assert filesystem_entered is False


def test_runtime_version_capability_preserves_entry_and_authority_subversions() -> None:
    for source_id in ("S08", "S09", "S21"):
        contract = get_source_contract(source_id).runtime_observation_contract
        assert contract is not None
        assert contract.entry_contract.contract_version == 1
        assert contract.authority_requirement.authority_contract_version == 1


@pytest.mark.parametrize(
    "family,field_name",
    (
        ("runtime", "entry_contract"),
        ("entry_contract", "path_contract"),
        ("runtime", "mutation_evidence_contract"),
        ("runtime", "filesystem_evidence_policy"),
    ),
)
def test_runtime_package_builder_registry_policy_normalizes_nested_contract_failures_to_schema_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    family: str,
    field_name: str,
) -> None:
    malformed = _contract_with_nested_mutation(
        _runtime_contract_copy(),
        family,
        field_name,
        object(),
    )
    _assert_registry_schema_failure_before_filesystem(tmp_path, monkeypatch, malformed)


def test_runtime_package_builder_registry_policy_rejects_invalid_metadata_before_filesystem_access(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    contract = _contract_with_nested_mutation(
        _runtime_contract_copy(),
        "mutation_evidence_contract",
        "required_steps",
        (),
    )
    _assert_registry_schema_failure_before_filesystem(tmp_path, monkeypatch, contract)


def test_runtime_package_builder_registry_policy_accepts_exact_committed_contract(
    tmp_path: Path,
) -> None:
    observation = _build_runtime_tree(tmp_path, {"a.txt": b"a"})
    assert observation.source_id == "S08"
    assert observation.record_count == 1


@pytest.mark.parametrize("source_id,expected", (("UNKNOWN", A1FailureCode.CONTRACT_UNAVAILABLE), ("S01", A1FailureCode.BINDING_FAILURE)))
def test_runtime_package_builder_preserves_source_failure_taxonomy(
    tmp_path: Path,
    source_id: str,
    expected: A1FailureCode,
) -> None:
    builder = _builder()
    _assert_runtime_failure(expected, lambda: builder(source_id, _authority(), tmp_path))


def test_runtime_package_builder_has_no_publication_or_a7_dependency() -> None:
    _builder()
    imported_modules = {getattr(value, "__module__", "") for value in runtime.__dict__.values()}
    assert all(not module.startswith("src.research.analysis") for module in imported_modules)
    source = inspect.getsource(runtime)
    for forbidden in ("source_authority", "physical_schema_validation", "logical_views", "reconciliation", "confirmation"):
        assert forbidden not in source


def _pair_symbols():
    assert hasattr(runtime, "ValidatedRuntimeObservationPair")
    assert hasattr(runtime, "validate_independent_runtime_observation_pair")
    return (
        runtime.ValidatedRuntimeObservationPair,
        runtime.validate_independent_runtime_observation_pair,
    )


def _valid_runtime_pair_members():
    baseline = _observation("S08")
    rerun_authority = _authority(
        "S09",
        expected_inventory=baseline.authority.expected_inventory,
        execution_identity=_identity("rerun-execution"),
        package_instance_identity=_identity("rerun-package-instance"),
        generation_provenance_identity=_identity("rerun-generation-provenance"),
        operational_root_fingerprint="rerun-root-fingerprint",
    )
    rerun = _observation("S09", authority=rerun_authority, entries=baseline.entries)
    return baseline, rerun


def _assert_pair_failure(
    expected_code: A1FailureCode,
    expected_message: str,
    operation,
) -> None:
    with pytest.raises(RuntimeObservationValidationError) as error:
        operation()
    _assert_code(error, expected_code)
    assert type(str(error.value)) is str
    assert str(error.value) == expected_message


def _runtime_source_with_pair_mutation(source_id: str, field_name: str, value: object):
    source = replace(get_source_contract(source_id))
    contract = replace(source.runtime_observation_contract)
    pair = replace(contract.pair_contract)
    object.__setattr__(pair, field_name, value)
    object.__setattr__(contract, "pair_contract", pair)
    object.__setattr__(source, "runtime_observation_contract", contract)
    return source


def test_independent_runtime_pair_public_api_is_exact() -> None:
    assert runtime.__all__ == PUBLIC_EXPORTS
    pair_type, validator = _pair_symbols()
    assert pair_type.__name__ == "ValidatedRuntimeObservationPair"
    assert list(inspect.signature(validator).parameters) == [
        "baseline",
        "independent_rerun",
    ]
    for forbidden in (
        "RuntimeObservationEvaluation",
    ):
        assert not hasattr(runtime, forbidden)


def test_validated_runtime_observation_pair_has_exact_frozen_domain() -> None:
    pair_type, validator = _pair_symbols()
    baseline, rerun = _valid_runtime_pair_members()
    result = validator(baseline, rerun)
    assert is_dataclass(pair_type)
    assert pair_type.__dataclass_params__.frozen is True
    assert tuple(field.name for field in fields(pair_type)) == (
        "baseline",
        "independent_rerun",
    )
    assert result.baseline is baseline
    assert result.independent_rerun is rerun
    with pytest.raises(FrozenInstanceError):
        result.baseline = rerun


def test_validated_runtime_observation_pair_exposes_no_identity_or_claim_fields() -> None:
    _, validator = _pair_symbols()
    result = validator(*_valid_runtime_pair_members())
    for name in (
        "identity",
        "digest",
        "is_independent",
        "is_valid",
        "independent_computation_proven",
        "publication_valid",
        "confirmed",
        "reconciled",
        "temporal_classification",
        "serialize",
        "to_dict",
    ):
        assert not hasattr(result, name)


def test_validated_runtime_observation_pair_equality_is_structural() -> None:
    pair_type, validator = _pair_symbols()
    baseline, rerun = _valid_runtime_pair_members()
    first = validator(baseline, rerun)
    second = validator(baseline, rerun)
    assert first == second
    assert first == pair_type(baseline=baseline, independent_rerun=rerun)


@pytest.mark.parametrize("member", ("same", "reversed", "provenance", "tree"))
def test_validated_runtime_observation_pair_direct_construction_cannot_bypass_validation(member: str) -> None:
    pair_type, _ = _pair_symbols()
    baseline, rerun = _valid_runtime_pair_members()
    if member == "same":
        invalid = (baseline, baseline)
    elif member == "reversed":
        invalid = (rerun, baseline)
    elif member == "provenance":
        invalid = (baseline, replace(rerun, authority=baseline.authority))
    else:
        different = _entry(content=b"different")
        invalid = (baseline, replace(rerun, entries=(different,)))
    with pytest.raises(RuntimeObservationValidationError):
        pair_type(baseline=invalid[0], independent_rerun=invalid[1])


class _RuntimeObservationSubclass(RuntimePackageObservation):
    pass


@pytest.mark.parametrize("invalid", (None, {}, [], (), b"x", "x", object()))
def test_independent_runtime_pair_validator_requires_exact_baseline_type(invalid: object) -> None:
    _, validator = _pair_symbols()
    _, rerun = _valid_runtime_pair_members()
    with pytest.raises(TypeError):
        validator(invalid, rerun)


@pytest.mark.parametrize("invalid", (None, {}, [], (), b"x", "x", object()))
def test_independent_runtime_pair_validator_requires_exact_rerun_type(invalid: object) -> None:
    _, validator = _pair_symbols()
    baseline, _ = _valid_runtime_pair_members()
    with pytest.raises(TypeError):
        validator(baseline, invalid)


@pytest.mark.parametrize("position", ("baseline", "rerun"))
def test_independent_runtime_pair_validator_rejects_observation_subclasses(position: str) -> None:
    _, validator = _pair_symbols()
    baseline, rerun = _valid_runtime_pair_members()
    source = baseline if position == "baseline" else rerun
    subclass = _RuntimeObservationSubclass(**source.__dict__)
    with pytest.raises(TypeError):
        validator(subclass, rerun) if position == "baseline" else validator(baseline, subclass)


def test_independent_runtime_pair_validation_validates_baseline_before_rerun(monkeypatch: pytest.MonkeyPatch) -> None:
    _, validator = _pair_symbols()
    baseline, rerun = _valid_runtime_pair_members()
    calls = []

    def observed(value):
        calls.append(value)
        return value

    monkeypatch.setattr(runtime, "validate_runtime_package_observation", observed)
    validator(baseline, rerun)
    assert calls == [baseline, rerun]


@pytest.mark.parametrize(
    "case",
    (
        "wrong_baseline_source",
        "wrong_baseline_role",
        "wrong_rerun_source",
        "wrong_rerun_role",
        "reversed",
    ),
)
def test_independent_runtime_pair_binding_preflight_precedes_constituent_validation(
    monkeypatch: pytest.MonkeyPatch,
    case: str,
) -> None:
    _, validator = _pair_symbols()
    baseline, rerun = _valid_runtime_pair_members()
    if case == "wrong_baseline_source":
        members = (replace(baseline, source_id="S09"), rerun)
    elif case == "wrong_baseline_role":
        members = (
            replace(baseline, role=RuntimeObservationRole.INDEPENDENT_RERUN),
            rerun,
        )
    elif case == "wrong_rerun_source":
        members = (baseline, replace(rerun, source_id="S08"))
    elif case == "wrong_rerun_role":
        members = (baseline, replace(rerun, role=RuntimeObservationRole.BASELINE))
    else:
        members = (rerun, baseline)
    calls = []

    def observed(value):
        calls.append(value)
        return value

    monkeypatch.setattr(runtime, "validate_runtime_package_observation", observed)
    _assert_pair_failure(
        A1FailureCode.BINDING_FAILURE,
        "runtime observation pair binding mismatch",
        lambda: validator(*members),
    )
    assert calls == []


@pytest.mark.parametrize(
    ("failing_member", "code"),
    (("baseline", A1FailureCode.BINDING_FAILURE), ("rerun", A1FailureCode.PROVENANCE_FAILURE)),
)
def test_independent_runtime_pair_validation_preserves_constituent_failure_code(
    monkeypatch: pytest.MonkeyPatch,
    failing_member: str,
    code: A1FailureCode,
) -> None:
    _, validator = _pair_symbols()
    baseline, rerun = _valid_runtime_pair_members()
    calls = []

    def observed(value):
        calls.append(value)
        if value is (baseline if failing_member == "baseline" else rerun):
            raise RuntimeObservationValidationError("constituent", failure_code=code)
        return value

    monkeypatch.setattr(runtime, "validate_runtime_package_observation", observed)
    _assert_pair_failure(code, "constituent", lambda: validator(baseline, rerun))
    assert calls == [baseline] if failing_member == "baseline" else [baseline, rerun]


@pytest.mark.parametrize("case", ("reversed", "baseline_twice", "rerun_twice", "baseline_role", "rerun_role"))
def test_independent_runtime_pair_rejects_invalid_s08_s09_binding(case: str) -> None:
    _, validator = _pair_symbols()
    baseline, rerun = _valid_runtime_pair_members()
    if case == "reversed":
        members = (rerun, baseline)
    elif case == "baseline_twice":
        members = (baseline, baseline)
    elif case == "rerun_twice":
        members = (rerun, rerun)
    elif case == "baseline_role":
        members = (replace(baseline, role=RuntimeObservationRole.INDEPENDENT_RERUN), rerun)
    else:
        members = (baseline, replace(rerun, role=RuntimeObservationRole.BASELINE))
    _assert_pair_failure(
        A1FailureCode.BINDING_FAILURE,
        "runtime observation pair binding mismatch",
        lambda: validator(*members),
    )


@pytest.mark.parametrize("source_id", ("S08", "S09"))
@pytest.mark.parametrize(
    ("field_name", "mutation"),
    (
        ("pair_contract", "wrong_type"),
        ("pair_contract", "missing"),
        ("source_id", "owner"),
        ("counterpart_source_id", "counterpart"),
        ("require_symmetric_pair", "false"),
        ("required_equal_fields", "missing"),
        ("required_equal_fields", "extra"),
        ("required_equal_fields", "reordered"),
        ("required_equal_fields", "duplicate"),
        ("required_distinct_fields", "missing"),
        ("required_distinct_fields", "extra"),
        ("required_distinct_fields", "reordered"),
        ("required_distinct_fields", "duplicate"),
        ("exact_comparison_fields", "missing"),
        ("exact_comparison_fields", "extra"),
        ("exact_comparison_fields", "reordered"),
        ("exact_comparison_fields", "duplicate"),
    ),
)
def test_independent_runtime_pair_validator_rejects_corrupted_registry_pair_metadata(
    monkeypatch: pytest.MonkeyPatch,
    source_id: str,
    field_name: str,
    mutation: str,
) -> None:
    _, validator = _pair_symbols()
    baseline, rerun = _valid_runtime_pair_members()
    original_get = runtime.get_source_contract
    source = replace(get_source_contract(source_id))
    contract = replace(source.runtime_observation_contract)
    if field_name == "pair_contract" and mutation == "wrong_type":
        object.__setattr__(contract, "pair_contract", object())
    elif field_name == "pair_contract" and mutation == "missing":
        object.__setattr__(contract, "pair_contract", None)
    else:
        pair = replace(contract.pair_contract)
        original = getattr(pair, field_name)
        if mutation == "owner":
            invalid = "S99"
        elif mutation == "counterpart":
            invalid = source_id
        elif mutation == "false":
            invalid = False
        elif mutation == "missing":
            invalid = original[:-1]
        elif mutation == "extra":
            invalid = original + ("unknown_pair_field",)
        elif mutation == "reordered":
            invalid = tuple(reversed(original))
        else:
            invalid = original + (original[0],)
        object.__setattr__(pair, field_name, invalid)
        object.__setattr__(contract, "pair_contract", pair)
    object.__setattr__(source, "runtime_observation_contract", contract)
    monkeypatch.setattr(
        runtime,
        "get_source_contract",
        lambda requested: source if requested == source_id else original_get(requested),
    )
    _assert_pair_failure(
        A1FailureCode.SCHEMA_FAILURE,
        "unsupported runtime pair contract metadata",
        lambda: validator(baseline, rerun),
    )


@pytest.mark.parametrize(
    "field_name",
    get_source_contract("S08").runtime_observation_contract.pair_contract.required_equal_fields,
)
def test_independent_runtime_pair_rejects_required_equal_field_mismatch(
    monkeypatch: pytest.MonkeyPatch,
    field_name: str,
) -> None:
    _, validator = _pair_symbols()
    baseline, rerun = _valid_runtime_pair_members()
    replacements = {
        "scientific_run_identity": _identity("other-scientific-run"),
        "implementation_identity": _identity("other-implementation"),
        "frozen_input_identities": (_identity("other-input"),),
        "package_contract_identity": _identity("other-package-contract"),
        "package_contract_version": 2,
        "expected_inventory": ("other.txt",),
        "entry_ordering": RuntimeEntryOrdering.DECLARED_INVENTORY,
    }
    rerun = replace(
        rerun,
        authority=_forge_authority(
            rerun.authority,
            **{field_name: replacements[field_name]},
        ),
    )
    monkeypatch.setattr(runtime, "validate_runtime_package_observation", lambda value: value)
    _assert_pair_failure(
        A1FailureCode.PROVENANCE_FAILURE,
        "runtime observation pair provenance mismatch",
        lambda: validator(baseline, rerun),
    )


@pytest.mark.parametrize(
    "field_name",
    tuple(
        field
        for field in get_source_contract("S08").runtime_observation_contract.pair_contract.required_distinct_fields
        if field != "runtime_role"
    ),
)
def test_independent_runtime_pair_requires_every_authority_distinct_field_to_differ(field_name: str) -> None:
    _, validator = _pair_symbols()
    baseline, rerun = _valid_runtime_pair_members()
    rerun = replace(
        rerun,
        authority=_forge_authority(
            rerun.authority,
            **{field_name: getattr(baseline.authority, field_name)},
        ),
    )
    _assert_pair_failure(
        A1FailureCode.PROVENANCE_FAILURE,
        "runtime observation pair provenance mismatch",
        lambda: validator(baseline, rerun),
    )


@pytest.mark.parametrize("field_name", ("unknown_authority_field", "relative_path"))
def test_independent_runtime_pair_validator_rejects_unknown_or_invalid_pair_field_ownership(
    monkeypatch: pytest.MonkeyPatch,
    field_name: str,
) -> None:
    _, validator = _pair_symbols()
    baseline, rerun = _valid_runtime_pair_members()
    source = _runtime_source_with_pair_mutation(
        "S08",
        "required_equal_fields",
        (field_name,),
    )
    original_get = runtime.get_source_contract
    monkeypatch.setattr(
        runtime,
        "get_source_contract",
        lambda requested: source if requested == "S08" else original_get(requested),
    )
    _assert_pair_failure(
        A1FailureCode.SCHEMA_FAILURE,
        "unsupported runtime pair contract metadata",
        lambda: validator(baseline, rerun),
    )


@pytest.mark.parametrize("mismatch", ("count", "order", "relative_path", "byte_count", "sha256", "same_length_bytes", "different_length_bytes"))
def test_independent_runtime_pair_rejects_package_tree_mismatch(
    monkeypatch: pytest.MonkeyPatch,
    mismatch: str,
) -> None:
    _, validator = _pair_symbols()
    first = _entry("a.txt", b"a")
    second = _entry("b.txt", b"b")
    baseline, rerun = _valid_runtime_pair_members()
    baseline = replace(baseline, entries=(first, second))
    rerun = replace(rerun, entries=(first, second))
    if mismatch == "count":
        entries = (first,)
    elif mismatch == "order":
        entries = (second, first)
    else:
        changed = replace(first)
        replacement = {
            "relative_path": "c.txt",
            "byte_count": 2,
            "sha256": "0" * 64,
            "same_length_bytes": b"z",
            "different_length_bytes": b"longer",
        }[mismatch]
        target = "content_bytes" if mismatch.endswith("bytes") else mismatch
        object.__setattr__(changed, target, replacement)
        entries = (changed, second)
    rerun = replace(rerun, entries=entries)
    monkeypatch.setattr(runtime, "validate_runtime_package_observation", lambda value: value)
    _assert_pair_failure(
        A1FailureCode.PROVENANCE_FAILURE,
        "runtime observation package-tree mismatch",
        lambda: validator(baseline, rerun),
    )


def test_independent_runtime_pair_returns_original_validated_observations() -> None:
    pair_type, validator = _pair_symbols()
    baseline, rerun = _valid_runtime_pair_members()
    result = validator(baseline, rerun)
    assert type(result) is pair_type
    assert result.baseline is baseline
    assert result.independent_rerun is rerun


def test_independent_runtime_pair_adds_no_sort_hash_io_or_rebuild_work(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _, validator = _pair_symbols()
    baseline, rerun = _valid_runtime_pair_members()

    def forbidden(*args, **kwargs):
        raise AssertionError("pair validation must remain in memory")

    for name in (
        "build_runtime_package_observation",
        "_snapshot_root_metadata",
        "_scan_complete_tree",
        "_acquire_tree_pass",
    ):
        monkeypatch.setattr(runtime, name, forbidden)
    monkeypatch.setattr(
        runtime,
        "validate_runtime_package_observation",
        lambda observation: observation,
    )
    monkeypatch.setattr(runtime, "sorted", forbidden, raising=False)
    monkeypatch.setattr(runtime.hashlib, "sha256", forbidden)
    result = validator(baseline, rerun)
    assert result.baseline is baseline
    assert result.independent_rerun is rerun


def test_independent_runtime_pair_uses_bounded_incremental_entry_comparison(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _, validator = _pair_symbols()
    baseline, rerun = _valid_runtime_pair_members()
    entries = (
        _entry("a.txt", b"a"),
        _entry("b.txt", b"b"),
        _entry("c.txt", b"c"),
    )
    baseline = replace(baseline, entries=entries)
    rerun = replace(rerun, entries=entries)
    calls = []
    original_resolver = runtime._resolve_entry_value

    def observed(entry, field_name):
        calls.append((id(entry), field_name))
        return original_resolver(entry, field_name)

    monkeypatch.setattr(
        runtime,
        "validate_runtime_package_observation",
        lambda observation: observation,
    )
    monkeypatch.setattr(runtime, "_resolve_entry_value", observed)
    result = validator(baseline, rerun)
    assert result.baseline is baseline
    assert result.independent_rerun is rerun
    assert len(calls) == 2 * len(entries) * len(ENTRY_FIELDS)
    for entry in entries:
        for field_name in ENTRY_FIELDS:
            assert calls.count((id(entry), field_name)) == 2

    source = inspect.getsource(runtime._validate_pair_members)
    assert "sorted(" not in source
    assert "build_runtime_package_observation" not in source
    assert "_scan_complete_tree" not in source
    assert "hashlib" not in source
    assert source.count("for baseline_entry, rerun_entry in zip(") == 1


def test_independent_runtime_pair_has_no_deferred_or_scientific_claim_dependency() -> None:
    _, validator = _pair_symbols()
    source = inspect.getsource(validator)
    for forbidden in (
        "future_package",
        "manifest",
        "publication",
        "reconciliation",
        "temporal_classification",
        "confirmation",
        "Generation 1",
        "independent_computation_proven",
    ):
        assert forbidden not in source


FUTURE_PACKAGE_CONTRACT_IDENTITY = (
    "sha256:d5d6128fbef86af3a7f9d951bfad4ed20224c3803756a1237912e719a59d88b1"
)
FUTURE_PACKAGE_CONTRACT_VERSION = 1
FUTURE_RESULT_FORBIDDEN_FIELDS = (
    "identity",
    "digest",
    "package_identity",
    "manifest",
    "manifest_valid",
    "is_valid",
    "is_reconciled",
    "reconciliation_result",
    "classification",
    "is_confirmed",
    "confirmed",
    "scientific_status",
)


def _future_symbols():
    assert hasattr(runtime, "ValidatedFuturePackageObservation")
    assert hasattr(runtime, "validate_future_package_observation")
    return (
        runtime.ValidatedFuturePackageObservation,
        runtime.validate_future_package_observation,
    )


def _future_package_observation(
    *,
    package_contract_identity: str = FUTURE_PACKAGE_CONTRACT_IDENTITY,
    package_contract_version: int = FUTURE_PACKAGE_CONTRACT_VERSION,
    manifest_bytes: bytes = b"not-json",
) -> RuntimePackageObservation:
    contract = get_source_contract("S21").runtime_observation_contract
    assert contract is not None
    entries = tuple(
        _entry(
            path,
            manifest_bytes if path == contract.manifest_path else path.encode("utf-8"),
        )
        for path in contract.declared_inventory
    )
    authority = _authority("S21", expected_inventory=contract.declared_inventory)
    if (
        package_contract_identity != authority.package_contract_identity
        or package_contract_version != authority.package_contract_version
    ):
        authority = _forge_authority(
            authority,
            package_contract_identity=package_contract_identity,
            package_contract_version=package_contract_version,
        )
    observation = RuntimePackageObservation(
        source_id="S21",
        runtime_contract_version=2,
        role=RuntimeObservationRole.FUTURE_TEMPORAL_PACKAGE,
        authority=authority,
        entries=entries,
    )
    assert validate_runtime_package_observation(observation) is observation
    return observation


def _assert_future_failure(
    operation,
    code: A1FailureCode,
    message: str,
) -> None:
    with pytest.raises(RuntimeObservationValidationError) as error:
        operation()
    _assert_code(error, code)
    assert str(error.value) == message


@pytest.mark.parametrize(
    "symbol",
    ("ValidatedFuturePackageObservation", "validate_future_package_observation"),
)
def test_future_package_observation_public_symbols_are_required(symbol: str) -> None:
    assert runtime.__all__ == PUBLIC_EXPORTS
    assert hasattr(runtime, symbol)


def test_future_package_observation_public_validator_signature_is_exact() -> None:
    wrapper_type, validator = _future_symbols()
    signature = inspect.signature(validator)
    assert tuple(signature.parameters) == ("observation",)
    parameter = signature.parameters["observation"]
    assert parameter.kind is inspect.Parameter.POSITIONAL_OR_KEYWORD
    assert parameter.default is inspect.Parameter.empty
    assert parameter.annotation in (RuntimePackageObservation, "RuntimePackageObservation")
    assert signature.return_annotation in (
        wrapper_type,
        "ValidatedFuturePackageObservation",
    )


def test_validated_future_package_observation_has_exact_frozen_domain() -> None:
    wrapper_type, validator = _future_symbols()
    observation = _future_package_observation()
    result = validator(observation)
    assert is_dataclass(wrapper_type)
    assert wrapper_type.__dataclass_params__.frozen is True
    assert tuple(field.name for field in fields(wrapper_type)) == ("observation",)
    assert fields(wrapper_type)[0].type in (
        RuntimePackageObservation,
        "RuntimePackageObservation",
    )
    assert result.observation is observation
    with pytest.raises(FrozenInstanceError):
        result.observation = observation


class _RuntimePackageObservationSubclass(RuntimePackageObservation):
    pass


@pytest.mark.parametrize(
    "invalid_factory",
    (
        lambda: None,
        lambda: "S21",
        lambda: b"S21",
        lambda: {},
        lambda: (),
        lambda: [],
        object,
        lambda: _RuntimePackageObservationSubclass(
            **{
                field.name: getattr(_future_package_observation(), field.name)
                for field in fields(RuntimePackageObservation)
            }
        ),
        lambda: runtime.ValidatedRuntimeObservationPair(*_valid_runtime_pair_members()),
    ),
)
def test_future_package_observation_rejects_nonexact_input(invalid_factory) -> None:
    _, validator = _future_symbols()
    with pytest.raises(TypeError) as error:
        validator(invalid_factory())
    assert str(error.value) == "observation must be an exact RuntimePackageObservation"


def test_future_package_observation_preserves_generic_failure_precedence(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _, validator = _future_symbols()
    observation = _future_package_observation()
    expected = RuntimeObservationValidationError(
        "generic constituent failure",
        failure_code=A1FailureCode.CARDINALITY_FAILURE,
    )
    lookups = []

    def fail_generic(value):
        assert value is observation
        raise expected

    monkeypatch.setattr(runtime, "validate_runtime_package_observation", fail_generic)
    monkeypatch.setattr(
        runtime,
        "get_source_contract",
        lambda source_id: lookups.append(source_id),
    )
    monkeypatch.setattr(
        runtime,
        "get_future_package_contract_authority",
        lambda: lookups.append("authority"),
        raising=False,
    )
    with pytest.raises(RuntimeObservationValidationError) as error:
        validator(observation)
    assert error.value is expected
    assert lookups == []


def test_future_package_observation_preserves_wrong_role_generic_failure() -> None:
    _, validator = _future_symbols()
    observation = replace(
        _future_package_observation(),
        role=RuntimeObservationRole.BASELINE,
    )
    _assert_future_failure(
        lambda: validator(observation),
        A1FailureCode.BINDING_FAILURE,
        "runtime observation role mismatch",
    )


@pytest.mark.parametrize("source_id", ("S08", "S09"))
def test_future_package_observation_rejects_valid_other_runtime_binding(
    source_id: str,
) -> None:
    _, validator = _future_symbols()
    observation = _observation(source_id)
    assert validate_runtime_package_observation(observation) is observation
    _assert_future_failure(
        lambda: validator(observation),
        A1FailureCode.BINDING_FAILURE,
        "future package observation binding mismatch",
    )


def test_future_package_observation_generic_noncanonical_provenance_is_positive_control() -> None:
    observation = _future_package_observation(
        package_contract_identity=_identity("noncanonical-future-contract"),
    )
    assert validate_runtime_package_observation(observation) is observation


@pytest.mark.parametrize(
    "field_name,replacement_value",
    (
        ("package_contract_identity", _identity("noncanonical-future-contract")),
        ("package_contract_version", 2),
    ),
)
def test_future_package_observation_rejects_noncanonical_provenance(
    field_name: str,
    replacement_value: object,
) -> None:
    _, validator = _future_symbols()
    observation = _future_package_observation()
    observation = replace(
        observation,
            authority=_forge_authority(
                observation.authority,
                **{field_name: replacement_value},
        ),
    )
    assert validate_runtime_package_observation(observation) is observation
    _assert_future_failure(
        lambda: validator(observation),
        A1FailureCode.PROVENANCE_FAILURE,
        "future package contract authority mismatch",
    )


def _alternate_future_authority(field_name: str) -> FuturePackageContractAuthority:
    authority = get_future_package_contract_authority()
    changes = {
        "role": {"role": RuntimeObservationRole.BASELINE},
        "declared_inventory": {
            "declared_inventory": ("another.csv",) + authority.declared_inventory[1:]
        },
        "ordering": {"ordering": RuntimeEntryOrdering.UTF8_RELATIVE_PATH},
        "expected_cardinality": {
            "declared_inventory": (authority.manifest_path,),
            "expected_cardinality": 1,
        },
        "manifest_path": {
            "declared_inventory": authority.declared_inventory[:-1]
            + ("another_manifest.json",),
            "manifest_path": "another_manifest.json",
        },
        "prohibited_paths": {"prohibited_paths": ("other_manifest.json",)},
        "allow_nested_declared_paths": {"allow_nested_declared_paths": True},
    }[field_name]
    return replace(authority, **changes)


@pytest.mark.parametrize(
    "field_name",
    (
        "role",
        "declared_inventory",
        "ordering",
        "expected_cardinality",
        "manifest_path",
        "prohibited_paths",
        "allow_nested_declared_paths",
    ),
)
def test_future_package_observation_rejects_registry_authority_metadata_disagreement(
    monkeypatch: pytest.MonkeyPatch,
    field_name: str,
) -> None:
    _, validator = _future_symbols()
    observation = _future_package_observation()
    monkeypatch.setattr(
        runtime,
        "validate_runtime_package_observation",
        lambda value: value,
    )
    alternate = _alternate_future_authority(field_name)
    monkeypatch.setattr(
        runtime,
        "get_future_package_contract_authority",
        lambda: alternate,
        raising=False,
    )
    _assert_future_failure(
        lambda: validator(observation),
        A1FailureCode.SCHEMA_FAILURE,
        "unsupported future package observation contract metadata",
    )


@pytest.mark.parametrize("mutation", ("runtime_version", "authority_binding"))
def test_future_package_observation_rejects_mutated_s21_registry_binding(
    monkeypatch: pytest.MonkeyPatch,
    mutation: str,
) -> None:
    _, validator = _future_symbols()
    observation = _future_package_observation()
    source = get_source_contract("S21")
    contract = source.runtime_observation_contract
    assert contract is not None
    changes = (
        {"runtime_contract_version": 3}
        if mutation == "runtime_version"
        else {
            "future_package_contract_authority": replace(
                get_future_package_contract_authority(),
                contract_identity=_identity("alternate-authority"),
            )
        }
    )
    mutated_source = replace(
        source,
        runtime_observation_contract=replace(contract, **changes),
    )
    monkeypatch.setattr(
        runtime,
        "validate_runtime_package_observation",
        lambda value: value,
    )
    monkeypatch.setattr(
        runtime,
        "get_source_contract",
        lambda source_id: mutated_source,
    )
    _assert_future_failure(
        lambda: validator(observation),
        A1FailureCode.SCHEMA_FAILURE,
        "unsupported future package observation contract metadata",
    )


def test_future_package_observation_reports_missing_call_time_contract(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _, validator = _future_symbols()
    observation = _future_package_observation()
    monkeypatch.setattr(
        runtime,
        "validate_runtime_package_observation",
        lambda value: value,
    )
    monkeypatch.setattr(
        runtime,
        "get_source_contract",
        lambda source_id: (_ for _ in ()).throw(KeyError(source_id)),
    )
    _assert_future_failure(
        lambda: validator(observation),
        A1FailureCode.CONTRACT_UNAVAILABLE,
        "future package observation contract is unavailable",
    )


def test_future_package_observation_reports_missing_canonical_authority(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _, validator = _future_symbols()
    observation = _future_package_observation()
    monkeypatch.setattr(
        runtime,
        "get_future_package_contract_authority",
        lambda: (_ for _ in ()).throw(KeyError("authority")),
        raising=False,
    )
    _assert_future_failure(
        lambda: validator(observation),
        A1FailureCode.CONTRACT_UNAVAILABLE,
        "future package observation contract is unavailable",
    )


class _FuturePackageContractAuthoritySubclass(FuturePackageContractAuthority):
    pass


def _future_authority_subclass() -> FuturePackageContractAuthority:
    authority = get_future_package_contract_authority()
    return _FuturePackageContractAuthoritySubclass(
        **{field.name: getattr(authority, field.name) for field in fields(authority)}
    )


@pytest.mark.parametrize(
    "invalid_factory",
    (lambda: None, object, lambda: {}, _future_authority_subclass),
)
def test_future_package_observation_rejects_wrong_canonical_authority_carrier(
    monkeypatch: pytest.MonkeyPatch,
    invalid_factory,
) -> None:
    _, validator = _future_symbols()
    observation = _future_package_observation()
    invalid = invalid_factory()
    monkeypatch.setattr(
        runtime,
        "get_future_package_contract_authority",
        lambda: invalid,
        raising=False,
    )
    _assert_future_failure(
        lambda: validator(observation),
        A1FailureCode.SCHEMA_FAILURE,
        "unsupported future package observation contract metadata",
    )


def test_future_package_observation_canonical_success_retains_original_observation() -> None:
    wrapper_type, validator = _future_symbols()
    observation = _future_package_observation()
    result = validator(observation)
    assert type(result) is wrapper_type
    assert result.observation is observation


def test_validated_future_package_observation_direct_construction_is_protected() -> None:
    wrapper_type, validator = _future_symbols()
    canonical = _future_package_observation()
    assert wrapper_type(canonical) == validator(canonical)
    noncanonical = replace(
        canonical,
        authority=_forge_authority(
            canonical.authority,
            package_contract_identity=_identity("noncanonical-direct"),
        ),
    )
    _assert_future_failure(
        lambda: wrapper_type(noncanonical),
        A1FailureCode.PROVENANCE_FAILURE,
        "future package contract authority mismatch",
    )


@pytest.mark.parametrize("source_id", ("S08", "S09"))
def test_validated_future_package_observation_direct_construction_rejects_other_roles(
    source_id: str,
) -> None:
    wrapper_type, _ = _future_symbols()
    _assert_future_failure(
        lambda: wrapper_type(_observation(source_id)),
        A1FailureCode.BINDING_FAILURE,
        "future package observation binding mismatch",
    )


def test_validated_future_package_observation_is_deterministic_and_claim_free() -> None:
    _, validator = _future_symbols()
    observation = _future_package_observation()
    first = validator(observation)
    second = validator(replace(observation))
    assert first == second
    assert tuple(field.name for field in fields(first)) == ("observation",)
    for field_name in FUTURE_RESULT_FORBIDDEN_FIELDS:
        assert not hasattr(first, field_name)


def test_future_package_observation_accepts_opaque_non_json_manifest() -> None:
    _, validator = _future_symbols()
    observation = _future_package_observation(manifest_bytes=b"not-json")
    result = validator(observation)
    manifest = result.observation.entries[-1]
    assert manifest.relative_path == "manifest.json"
    assert manifest.content_bytes == b"not-json"


def test_future_package_observation_adds_no_io_hash_sort_or_rebuild_work(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _, validator = _future_symbols()
    observation = _future_package_observation()

    def forbidden(*args, **kwargs):
        raise AssertionError("future-package validation must remain in memory")

    for name in (
        "build_runtime_package_observation",
        "_snapshot_root_metadata",
        "_scan_complete_tree",
        "_acquire_tree_pass",
        "_read_stable_file",
    ):
        if hasattr(runtime, name):
            monkeypatch.setattr(runtime, name, forbidden)
    monkeypatch.setattr(runtime, "sorted", forbidden, raising=False)
    monkeypatch.setattr(runtime.hashlib, "sha256", forbidden)
    result = validator(observation)
    assert result.observation is observation


def _future_forbidden_import(module_name: str) -> bool:
    forbidden_prefixes = (
        "src.research.analysis",
        "src.research.temporal_stability.source_authority",
        "src.research.temporal_stability.physical_schema_validation",
        "src.research.temporal_stability.logical_views",
        "src.research.temporal_stability.reconciliation",
        "src.research.temporal_stability.temporal_classification",
        "src.research.temporal_stability.confirmation",
        "src.research.temporal_stability.a7",
        "src.research.temporal_stability.a7_primitives",
    )
    return any(
        module_name == prefix or module_name.startswith(prefix + ".")
        for prefix in forbidden_prefixes
    )


def test_future_package_observation_has_no_forbidden_dependency_or_claim_surface() -> None:
    wrapper_type, validator = _future_symbols()
    with open(runtime.__file__, encoding="utf-8") as source_file:
        tree = ast.parse(source_file.read())
    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module is not None:
            imports.append(node.module)
    assert not any(_future_forbidden_import(name) for name in imports)
    source = inspect.getsource(validator)
    for forbidden in (
        "json.loads",
        "manifest_valid",
        "reconciliation",
        "classification",
        "confirmation",
        "publication",
    ):
        assert forbidden not in source
    assert tuple(field.name for field in fields(wrapper_type)) == ("observation",)


def test_future_package_observation_does_not_change_pair_api_or_semantics() -> None:
    _future_symbols()
    pair_type, pair_validator = _pair_symbols()
    baseline, rerun = _valid_runtime_pair_members()
    pair = pair_validator(baseline, rerun)
    assert type(pair) is pair_type
    assert pair.baseline is baseline
    assert pair.independent_rerun is rerun
