from __future__ import annotations

import hashlib
import inspect
from dataclasses import FrozenInstanceError, fields, is_dataclass, replace

import pytest

import src.research.temporal_stability.runtime_observations as runtime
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
    RuntimeEntryOrdering,
    RuntimeObservationRole,
    RuntimePathContract,
    SourceCategory,
)
from src.research.temporal_stability.source_contract_registry import (
    get_source_contract,
)


PUBLIC_EXPORTS = (
    "PackageTreeEntry",
    "RuntimeObservationAuthority",
    "RuntimeObservationValidationError",
    "RuntimePackageObservation",
    "validate_runtime_observation_authority",
    "validate_runtime_package_observation",
)
AUTHORITY_FIELDS = (
    "authority_contract_version",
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
    "build_runtime_package_observation",
    "validate_independent_runtime_observation_pair",
    "validate_future_package_observation",
    "ValidatedRuntimeObservationPair",
    "ValidatedFuturePackageObservation",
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
) -> RuntimeObservationAuthority:
    contract = get_source_contract(source_id).runtime_observation_contract
    assert contract is not None
    return RuntimeObservationAuthority(
        authority_contract_version=(
            contract.authority_requirement.authority_contract_version
        ),
        execution_identity=_identity("execution"),
        scientific_run_identity=_identity("scientific-run"),
        implementation_identity=_identity("implementation"),
        package_instance_identity=_identity("package-instance"),
        generation_provenance_identity=_identity("generation-provenance"),
        frozen_input_identities=tuple(
            sorted((_identity("input-a"), _identity("input-b")))
        ),
        operational_root_fingerprint="opaque-root-fingerprint",
        package_contract_identity=_identity("package-contract"),
        package_contract_version=1,
        expected_inventory=expected_inventory,
        entry_ordering=contract.ordering,
        authenticated=True,
    )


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


def _assert_code(
    error: pytest.ExceptionInfo[RuntimeObservationValidationError],
    expected: A1FailureCode,
) -> None:
    assert error.value.failure_code is expected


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
    replacement = replace(authority, execution_identity=_identity("other"))
    assert replacement.execution_identity != authority.execution_identity
    for field_name in IDENTITY_FIELDS[1:]:
        assert getattr(replacement, field_name) == getattr(authority, field_name)


def test_frozen_input_identities_are_nonempty_unique_and_ordered() -> None:
    values = tuple(sorted((_identity("one"), _identity("two"))))
    assert replace(_authority(), frozen_input_identities=values).frozen_input_identities == values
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
    assert replace(_authority(), operational_root_fingerprint=value).operational_root_fingerprint == value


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
    authority = replace(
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
    authority = replace(_authority(), authority_contract_version=2)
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
    authority = _authority("S21", expected_inventory=("nested/a.txt",))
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
    authority = replace(_authority(), authority_contract_version=2)
    with pytest.raises(RuntimeObservationValidationError):
        validate_runtime_package_observation(_observation(authority=authority))


def test_runtime_observation_rejects_authority_from_another_source_contract() -> None:
    authority = replace(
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
        "os",
        "pathlib",
        "stat",
        "src.research.analysis",
        "src.research.temporal_stability.source_authority",
        "src.research.temporal_stability.physical_schema_validation",
        "src.research.temporal_stability.logical_views",
    }
    assert imported_modules.isdisjoint(forbidden)
    source = inspect.getsource(runtime)
    assert "runtime_observations.py" not in source or "Path(" not in source


def test_runtime_observation_commit_one_excludes_future_phase_symbols() -> None:
    assert all(not hasattr(runtime, symbol) for symbol in DEFERRED_SYMBOLS)
