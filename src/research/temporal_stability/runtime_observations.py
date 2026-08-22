from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import os
import re
import stat
from pathlib import Path

from .source_contract_domain import (
    A1FailureCode,
    FuturePackageContractAuthority,
    RuntimeAuthorityRequirement,
    RuntimeEntryContract,
    RuntimeEntryOrdering,
    RuntimeFilesystemEvidencePolicy,
    RuntimeInventorySource,
    RuntimeMutationDetectionPolicy,
    RuntimeMutationEvidenceContract,
    RuntimeObservationContract,
    RuntimeObservationRole,
    RuntimePairCompatibilityContract,
    RuntimePathContract,
    SourceCategory,
)
from .source_contract_registry import (
    get_future_package_contract_authority,
    get_source_contract,
    get_source_contracts,
)


__all__ = (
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


@dataclass(frozen=True)
class _FilesystemMetadata:
    file_type: int
    device_identifier: int
    file_identifier: int
    size: int | None
    mtime_ns: int


@dataclass(frozen=True)
class _ClassifiedEntry:
    relative_path: str
    file_type: int


@dataclass(frozen=True)
class _FileEvidence:
    metadata: _FilesystemMetadata
    pre_metadata: _FilesystemMetadata
    descriptor_metadata: _FilesystemMetadata
    post_metadata: _FilesystemMetadata
    content_bytes: bytes


@dataclass(frozen=True)
class _TreePass:
    files: tuple[str, ...]
    directories: tuple[str, ...]
    evidence: tuple[_FileEvidence, ...]


_PREFIXED_SHA256 = re.compile(r"sha256:[0-9a-f]{64}\Z")
_RAW_SHA256 = re.compile(r"[0-9a-f]{64}\Z")
_MESSAGE_OMITTED = object()
_RUNTIME_PATH_BOOLEAN_FIELDS = (
    "case_sensitive",
    "allow_absolute",
    "allow_empty",
    "allow_nul",
    "allow_backslash",
    "allow_leading_separator",
    "allow_trailing_separator",
    "allow_repeated_separator",
    "allow_dot_component",
    "allow_dotdot_component",
    "allow_hidden_if_declared",
    "allow_nested_if_declared",
    "normalize_or_repair",
)
_SUPPORTED_RUNTIME_CONTRACT_CAPABILITIES = frozenset(
    {
        (RuntimeObservationRole.BASELINE, 1),
        (RuntimeObservationRole.INDEPENDENT_RERUN, 1),
        (RuntimeObservationRole.FUTURE_TEMPORAL_PACKAGE, 2),
    }
)


def _require_positive_integer(value: object, field_name: str) -> None:
    if type(value) is not int or value < 1:
        raise ValueError(f"{field_name} must be an exact positive integer")


def _require_prefixed_sha256(value: object, field_name: str) -> None:
    if type(value) is not str or _PREFIXED_SHA256.fullmatch(value) is None:
        raise ValueError(f"{field_name} must be a prefixed lowercase SHA-256")


def _validate_runtime_path_boolean_carriers(
    path_contract: RuntimePathContract,
) -> None:
    if any(
        type(getattr(path_contract, field_name)) is not bool
        for field_name in _RUNTIME_PATH_BOOLEAN_FIELDS
    ):
        raise TypeError("runtime path contract booleans must have exact bool carriers")


def _require_canonical_path(
    value: object,
    path_contract: RuntimePathContract,
) -> str:
    if type(path_contract) is not RuntimePathContract:
        raise TypeError("path_contract must be an exact RuntimePathContract")
    if (
        path_contract.separator != "/"
        or path_contract.case_sensitive is not True
        or path_contract.unicode_normalization != "NONE"
        or path_contract.normalize_or_repair is not False
    ):
        raise ValueError("runtime path contract uses an unsupported mode")
    if type(value) is not str:
        raise ValueError("relative path must be an exact string")
    if not value:
        if path_contract.allow_empty:
            return value
        raise ValueError("relative path must be a nonempty exact string")
    if value.startswith("/") and not (
        path_contract.allow_absolute or path_contract.allow_leading_separator
    ):
        raise ValueError("relative path must not have a leading separator")
    if value.endswith("/") and not path_contract.allow_trailing_separator:
        raise ValueError("relative path must not have a trailing separator")
    if "//" in value and not path_contract.allow_repeated_separator:
        raise ValueError("relative path must not repeat its separator")
    if "\\" in value and not path_contract.allow_backslash:
        raise ValueError("relative path must not contain a backslash")
    if "\x00" in value and not path_contract.allow_nul:
        raise ValueError("relative path must not contain NUL")
    if value.startswith("/") and not path_contract.allow_absolute:
        raise ValueError("relative path is not canonical POSIX")
    components = value.split(path_contract.separator)
    if any(component == "" for component in components) and not (
        path_contract.allow_leading_separator
        or path_contract.allow_trailing_separator
        or path_contract.allow_repeated_separator
    ):
        raise ValueError("relative path contains an empty component")
    if "." in components and not path_contract.allow_dot_component:
        raise ValueError("relative path contains a dot component")
    if ".." in components and not path_contract.allow_dotdot_component:
        raise ValueError("relative path contains a dot-dot component")
    if (
        any(component.startswith(".") and component not in {".", ".."} for component in components)
        and not path_contract.allow_hidden_if_declared
    ):
        raise ValueError("relative path contains a prohibited hidden component")
    if len(components) > 1 and not path_contract.allow_nested_if_declared:
        raise ValueError("nested relative paths are prohibited")
    try:
        value.encode("utf-8", errors="strict")
    except UnicodeEncodeError as error:
        raise ValueError("relative path is not valid UTF-8") from error
    return value


def _resolve_canonical_path_contract() -> RuntimePathContract:
    path_contracts = tuple(
        source.runtime_observation_contract.entry_contract.path_contract
        for source in get_source_contracts()
        if source.runtime_observation_contract is not None
    )
    if not path_contracts or any(
        path_contract != path_contracts[0] for path_contract in path_contracts[1:]
    ):
        raise RuntimeError("runtime entry path contracts are not canonical")
    return path_contracts[0]


_CANONICAL_PATH_CONTRACT = _resolve_canonical_path_contract()


class RuntimeObservationValidationError(ValueError):
    def __init__(
        self,
        message: object = _MESSAGE_OMITTED,
        *,
        failure_code: A1FailureCode,
    ) -> None:
        if type(failure_code) is not A1FailureCode:
            raise TypeError("failure_code must be an A1FailureCode")
        if message is not _MESSAGE_OMITTED and type(message) is not str:
            raise TypeError("message must be an exact string when supplied")
        resolved_message = (
            failure_code.value if message is _MESSAGE_OMITTED else message
        )
        super().__init__(resolved_message)
        object.__setattr__(self, "_failure_code", failure_code)
        object.__setattr__(self, "_locked", True)

    def __setattr__(self, name: str, value: object) -> None:
        if getattr(self, "_locked", False) and name in {
            "_failure_code",
            "failure_code",
            "args",
        }:
            raise AttributeError("runtime validation error state is immutable")
        super().__setattr__(name, value)

    @property
    def failure_code(self) -> A1FailureCode:
        return self._failure_code


@dataclass(frozen=True)
class RuntimeObservationAuthority:
    authority_contract_version: int
    source_id: str
    issuer_identity: str
    issuer_contract_version: int
    issuer_evidence_identity: str
    issued_payload_identity: str
    execution_identity: str
    scientific_run_identity: str
    implementation_identity: str
    package_instance_identity: str
    generation_provenance_identity: str
    frozen_input_identities: tuple[str, ...]
    operational_root_fingerprint: str
    package_contract_identity: str
    package_contract_version: int
    expected_inventory: tuple[str, ...]
    entry_ordering: RuntimeEntryOrdering
    authenticated: bool
    authority_identity: str

    def __post_init__(self) -> None:
        _require_positive_integer(
            self.authority_contract_version,
            "authority_contract_version",
        )
        if type(self.source_id) is not str or not self.source_id:
            raise ValueError("source_id must be a nonempty exact string")
        _require_positive_integer(
            self.issuer_contract_version,
            "issuer_contract_version",
        )
        _require_positive_integer(
            self.package_contract_version,
            "package_contract_version",
        )
        for field_name in (
            "issuer_identity",
            "issuer_evidence_identity",
            "issued_payload_identity",
            "execution_identity",
            "scientific_run_identity",
            "implementation_identity",
            "package_instance_identity",
            "generation_provenance_identity",
            "package_contract_identity",
            "authority_identity",
        ):
            _require_prefixed_sha256(getattr(self, field_name), field_name)
        if type(self.frozen_input_identities) is not tuple:
            raise TypeError("frozen_input_identities must be an exact tuple")
        if not self.frozen_input_identities:
            raise ValueError("frozen_input_identities must be nonempty")
        for value in self.frozen_input_identities:
            _require_prefixed_sha256(value, "frozen_input_identities item")
        if len(set(self.frozen_input_identities)) != len(
            self.frozen_input_identities
        ):
            raise ValueError("frozen_input_identities must be unique")
        if self.frozen_input_identities != tuple(
            sorted(self.frozen_input_identities)
        ):
            raise ValueError("frozen_input_identities must be ordered")
        if (
            type(self.operational_root_fingerprint) is not str
            or not self.operational_root_fingerprint
        ):
            raise ValueError("operational_root_fingerprint must be nonempty")
        try:
            self.operational_root_fingerprint.encode("utf-8", errors="strict")
        except UnicodeEncodeError as error:
            raise ValueError(
                "operational_root_fingerprint must be valid UTF-8"
            ) from error
        if type(self.expected_inventory) is not tuple:
            raise TypeError("expected_inventory must be an exact tuple")
        if not self.expected_inventory:
            raise ValueError("expected_inventory must be nonempty")
        for path in self.expected_inventory:
            _require_canonical_path(path, _CANONICAL_PATH_CONTRACT)
        if len(set(self.expected_inventory)) != len(self.expected_inventory):
            raise ValueError("expected_inventory must be unique")
        if type(self.entry_ordering) is not RuntimeEntryOrdering:
            raise TypeError("entry_ordering must be a RuntimeEntryOrdering")
        if self.authenticated is not True:
            raise ValueError("authenticated must be exact True")
        if self.authority_identity != _runtime_authority_identity(self):
            raise ValueError("authority_identity mismatch")


def _runtime_authority_identity(authority: RuntimeObservationAuthority) -> str:
    projection = {
        "authenticated": authority.authenticated,
        "authority_contract_version": authority.authority_contract_version,
        "entry_ordering": authority.entry_ordering.value,
        "execution_identity": authority.execution_identity,
        "expected_inventory": list(authority.expected_inventory),
        "frozen_input_identities": list(authority.frozen_input_identities),
        "generation_provenance_identity": authority.generation_provenance_identity,
        "implementation_identity": authority.implementation_identity,
        "issued_payload_identity": authority.issued_payload_identity,
        "issuer_contract_version": authority.issuer_contract_version,
        "issuer_evidence_identity": authority.issuer_evidence_identity,
        "issuer_identity": authority.issuer_identity,
        "operational_root_fingerprint": authority.operational_root_fingerprint,
        "package_contract_identity": authority.package_contract_identity,
        "package_contract_version": authority.package_contract_version,
        "package_instance_identity": authority.package_instance_identity,
        "scientific_run_identity": authority.scientific_run_identity,
        "source_id": authority.source_id,
    }
    encoded = json.dumps(
        projection,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


@dataclass(frozen=True)
class PackageTreeEntry:
    relative_path: str
    byte_count: int
    sha256: str
    content_bytes: bytes

    def __post_init__(self) -> None:
        _require_canonical_path(self.relative_path, _CANONICAL_PATH_CONTRACT)
        if type(self.byte_count) is not int or self.byte_count < 0:
            raise ValueError("byte_count must be an exact nonnegative integer")
        if type(self.content_bytes) is not bytes:
            raise TypeError("content_bytes must be exact bytes")
        if self.byte_count != len(self.content_bytes):
            raise ValueError("byte_count does not match content_bytes")
        if type(self.sha256) is not str or _RAW_SHA256.fullmatch(self.sha256) is None:
            raise ValueError("sha256 must be a raw lowercase SHA-256")
        if hashlib.sha256(self.content_bytes).hexdigest() != self.sha256:
            raise ValueError("sha256 does not match content_bytes")


@dataclass(frozen=True)
class RuntimePackageObservation:
    source_id: str
    runtime_contract_version: int
    role: RuntimeObservationRole
    authority: RuntimeObservationAuthority
    entries: tuple[PackageTreeEntry, ...]

    def __post_init__(self) -> None:
        if type(self.source_id) is not str or not self.source_id:
            raise ValueError("source_id must be a nonempty exact string")
        _require_positive_integer(
            self.runtime_contract_version,
            "runtime_contract_version",
        )
        if type(self.role) is not RuntimeObservationRole:
            raise TypeError("role must be a RuntimeObservationRole")
        if type(self.authority) is not RuntimeObservationAuthority:
            raise TypeError("authority must be a RuntimeObservationAuthority")
        if type(self.entries) is not tuple:
            raise TypeError("entries must be an exact tuple")
        if not self.entries:
            raise ValueError("entries must be nonempty")
        if any(type(entry) is not PackageTreeEntry for entry in self.entries):
            raise TypeError("entries must contain exact PackageTreeEntry values")
        paths = tuple(entry.relative_path for entry in self.entries)
        if len(set(paths)) != len(paths):
            raise ValueError("entry paths must be unique")

    @property
    def record_count(self) -> int:
        return len(self.entries)

    @property
    def total_byte_count(self) -> int:
        return sum(entry.byte_count for entry in self.entries)


_PAIR_EQUAL_FIELDS = (
    "scientific_run_identity",
    "implementation_identity",
    "frozen_input_identities",
    "package_contract_identity",
    "package_contract_version",
    "expected_inventory",
    "entry_ordering",
)
_PAIR_DISTINCT_FIELDS = (
    "runtime_role",
    "execution_identity",
    "package_instance_identity",
    "generation_provenance_identity",
    "operational_root_fingerprint",
)
_PAIR_ENTRY_FIELDS = (
    "relative_path",
    "byte_count",
    "sha256",
    "content_bytes",
)
_PAIR_AUTHORITY_FIELDS = frozenset(
    _PAIR_EQUAL_FIELDS + tuple(
        field_name
        for field_name in _PAIR_DISTINCT_FIELDS
        if field_name != "runtime_role"
    )
)


def _pair_schema_error() -> RuntimeObservationValidationError:
    return RuntimeObservationValidationError(
        "unsupported runtime pair contract metadata",
        failure_code=A1FailureCode.SCHEMA_FAILURE,
    )


def _resolve_pair_value(
    observation: RuntimePackageObservation,
    field_name: str,
) -> object:
    if field_name == "runtime_role":
        return observation.role
    if field_name in _PAIR_AUTHORITY_FIELDS:
        return getattr(observation.authority, field_name)
    raise _pair_schema_error()


def _resolve_entry_value(entry: PackageTreeEntry, field_name: str) -> object:
    if field_name == "relative_path":
        return entry.relative_path
    if field_name == "byte_count":
        return entry.byte_count
    if field_name == "sha256":
        return entry.sha256
    if field_name == "content_bytes":
        return entry.content_bytes
    raise _pair_schema_error()


def _resolve_pair_contract(
    source_id: str,
    counterpart_source_id: str,
) -> RuntimePairCompatibilityContract:
    try:
        source = get_source_contract(source_id)
        runtime_contract = source.runtime_observation_contract
        pair_contract = runtime_contract.pair_contract
        if type(pair_contract) is not RuntimePairCompatibilityContract:
            raise TypeError("pair contract has an unsupported carrier")
        pair_contract.__post_init__()
        if (
            pair_contract.source_id != source_id
            or pair_contract.counterpart_source_id != counterpart_source_id
            or pair_contract.required_equal_fields != _PAIR_EQUAL_FIELDS
            or pair_contract.required_distinct_fields != _PAIR_DISTINCT_FIELDS
            or pair_contract.exact_comparison_fields != _PAIR_ENTRY_FIELDS
            or pair_contract.require_symmetric_pair is not True
        ):
            raise ValueError("pair contract is unsupported")
        return pair_contract
    except RuntimeObservationValidationError:
        raise
    except (AttributeError, KeyError, TypeError, ValueError) as error:
        raise _pair_schema_error() from error


def _validate_pair_members(
    baseline: RuntimePackageObservation,
    independent_rerun: RuntimePackageObservation,
) -> None:
    if type(baseline) is not RuntimePackageObservation:
        raise TypeError("baseline must be an exact RuntimePackageObservation")
    if type(independent_rerun) is not RuntimePackageObservation:
        raise TypeError(
            "independent_rerun must be an exact RuntimePackageObservation"
        )

    if (
        baseline.source_id != "S08"
        or baseline.role is not RuntimeObservationRole.BASELINE
        or independent_rerun.source_id != "S09"
        or independent_rerun.role is not RuntimeObservationRole.INDEPENDENT_RERUN
    ):
        raise RuntimeObservationValidationError(
            "runtime observation pair binding mismatch",
            failure_code=A1FailureCode.BINDING_FAILURE,
        )

    validate_runtime_package_observation(baseline)
    validate_runtime_package_observation(independent_rerun)

    baseline_contract = _resolve_pair_contract("S08", "S09")
    rerun_contract = _resolve_pair_contract("S09", "S08")
    if (
        baseline_contract.required_equal_fields
        != rerun_contract.required_equal_fields
        or baseline_contract.required_distinct_fields
        != rerun_contract.required_distinct_fields
        or baseline_contract.exact_comparison_fields
        != rerun_contract.exact_comparison_fields
        or baseline_contract.require_symmetric_pair
        is not rerun_contract.require_symmetric_pair
    ):
        raise _pair_schema_error()

    provenance_mismatch = False
    for field_name in baseline_contract.required_equal_fields:
        baseline_value = _resolve_pair_value(baseline, field_name)
        rerun_value = _resolve_pair_value(independent_rerun, field_name)
        if type(baseline_value) is not type(rerun_value) or baseline_value != rerun_value:
            provenance_mismatch = True
    for field_name in baseline_contract.required_distinct_fields:
        baseline_value = _resolve_pair_value(baseline, field_name)
        rerun_value = _resolve_pair_value(independent_rerun, field_name)
        if type(baseline_value) is not type(rerun_value) or baseline_value == rerun_value:
            provenance_mismatch = True
    if provenance_mismatch:
        raise RuntimeObservationValidationError(
            "runtime observation pair provenance mismatch",
            failure_code=A1FailureCode.PROVENANCE_FAILURE,
        )

    tree_mismatch = len(baseline.entries) != len(independent_rerun.entries)
    for baseline_entry, rerun_entry in zip(
        baseline.entries,
        independent_rerun.entries,
    ):
        for field_name in baseline_contract.exact_comparison_fields:
            baseline_value = _resolve_entry_value(baseline_entry, field_name)
            rerun_value = _resolve_entry_value(rerun_entry, field_name)
            if (
                type(baseline_value) is not type(rerun_value)
                or baseline_value != rerun_value
            ):
                tree_mismatch = True
    if tree_mismatch:
        raise RuntimeObservationValidationError(
            "runtime observation package-tree mismatch",
            failure_code=A1FailureCode.PROVENANCE_FAILURE,
        )


@dataclass(frozen=True)
class ValidatedRuntimeObservationPair:
    baseline: RuntimePackageObservation
    independent_rerun: RuntimePackageObservation

    def __post_init__(self) -> None:
        _validate_pair_members(self.baseline, self.independent_rerun)


def validate_independent_runtime_observation_pair(
    baseline: RuntimePackageObservation,
    independent_rerun: RuntimePackageObservation,
) -> ValidatedRuntimeObservationPair:
    return ValidatedRuntimeObservationPair(baseline, independent_rerun)


def _error(message: str, failure_code: A1FailureCode) -> RuntimeObservationValidationError:
    return RuntimeObservationValidationError(message, failure_code=failure_code)


def _validate_supported_runtime_contract_version(
    role: RuntimeObservationRole,
    runtime_contract_version: int,
) -> None:
    if (
        type(role) is not RuntimeObservationRole
        or type(runtime_contract_version) is not int
        or (role, runtime_contract_version)
        not in _SUPPORTED_RUNTIME_CONTRACT_CAPABILITIES
    ):
        raise _error(
            "unsupported runtime observation contract metadata",
            A1FailureCode.SCHEMA_FAILURE,
        )


def _resolve_runtime_contract(source_id: str) -> RuntimeObservationContract:
    try:
        source = get_source_contract(source_id)
    except (KeyError, TypeError) as error:
        raise _error(
            "runtime source contract is unavailable",
            A1FailureCode.CONTRACT_UNAVAILABLE,
        ) from error
    if source.category is not SourceCategory.RUNTIME_OBSERVATION:
        raise _error(
            "source is not a runtime observation",
            A1FailureCode.BINDING_FAILURE,
        )
    contract = source.runtime_observation_contract
    if contract is None:
        raise _error(
            "runtime observation contract is unavailable",
            A1FailureCode.CONTRACT_UNAVAILABLE,
        )
    return contract


def _validate_nested_policy(
    inventory: tuple[str, ...],
    contract: RuntimeObservationContract,
) -> None:
    if not contract.allow_nested_declared_paths and any(
        "/" in path for path in inventory
    ):
        raise _error(
            "nested runtime paths are prohibited",
            A1FailureCode.SCHEMA_FAILURE,
        )


def _validate_contract_paths(
    inventory: tuple[str, ...],
    contract: RuntimeObservationContract,
) -> None:
    path_contract = contract.entry_contract.path_contract
    try:
        for path in inventory:
            _require_canonical_path(path, path_contract)
    except (TypeError, ValueError) as error:
        raise _error(
            "runtime path violates the resolved contract",
            A1FailureCode.SCHEMA_FAILURE,
        ) from error


def validate_runtime_observation_authority(
    source_id: str,
    authority: RuntimeObservationAuthority,
) -> RuntimeObservationAuthority:
    if type(source_id) is not str or not source_id:
        raise TypeError("source_id must be a nonempty exact string")
    if type(authority) is not RuntimeObservationAuthority:
        raise TypeError("authority must be an exact RuntimeObservationAuthority")
    if authority.source_id != source_id:
        raise _error(
            "runtime authority source binding mismatch",
            A1FailureCode.BINDING_FAILURE,
        )
    contract = _resolve_runtime_contract(source_id)
    _validate_supported_runtime_contract_version(
        contract.role,
        contract.runtime_contract_version,
    )
    requirement = contract.authority_requirement
    if authority.authority_contract_version != requirement.authority_contract_version:
        raise _error("authority version mismatch", A1FailureCode.BINDING_FAILURE)
    if authority.entry_ordering is not contract.ordering:
        raise _error("authority ordering mismatch", A1FailureCode.BINDING_FAILURE)
    if authority.authenticated is not True:
        raise _error("authority is not authenticated", A1FailureCode.PROVENANCE_FAILURE)
    _validate_contract_paths(authority.expected_inventory, contract)
    _validate_nested_policy(authority.expected_inventory, contract)
    if contract.inventory_source is RuntimeInventorySource.AUTHORITY_QUALIFIED_INVOCATION:
        expected_order = tuple(
            sorted(authority.expected_inventory, key=lambda path: path.encode("utf-8"))
        )
        if authority.expected_inventory != expected_order:
            raise _error("authority inventory order is invalid", A1FailureCode.SCHEMA_FAILURE)
    elif contract.inventory_source is RuntimeInventorySource.STATIC_DECLARED:
        if (
            contract.expected_cardinality is not None
            and len(authority.expected_inventory) != contract.expected_cardinality
        ):
            raise _error(
                "authority inventory cardinality mismatch",
                A1FailureCode.CARDINALITY_FAILURE,
            )
        if authority.expected_inventory != contract.declared_inventory:
            raise _error("authority inventory mismatch", A1FailureCode.SCHEMA_FAILURE)
    else:
        raise _error("unsupported inventory source", A1FailureCode.SCHEMA_FAILURE)
    return authority


def validate_runtime_package_observation(
    observation: RuntimePackageObservation,
) -> RuntimePackageObservation:
    if type(observation) is not RuntimePackageObservation:
        raise TypeError("observation must be an exact RuntimePackageObservation")
    contract = _resolve_runtime_contract(observation.source_id)
    _validate_supported_runtime_contract_version(
        contract.role,
        contract.runtime_contract_version,
    )
    if observation.runtime_contract_version != contract.runtime_contract_version:
        raise _error("runtime contract version mismatch", A1FailureCode.BINDING_FAILURE)
    if observation.role is not contract.role:
        raise _error("runtime observation role mismatch", A1FailureCode.BINDING_FAILURE)
    validate_runtime_observation_authority(
        observation.source_id,
        observation.authority,
    )
    paths = tuple(entry.relative_path for entry in observation.entries)
    _validate_contract_paths(paths, contract)
    _validate_nested_policy(paths, contract)
    if contract.ordering is RuntimeEntryOrdering.UTF8_RELATIVE_PATH:
        if paths != tuple(sorted(paths, key=lambda path: path.encode("utf-8"))):
            raise _error("entry order is invalid", A1FailureCode.SCHEMA_FAILURE)
    elif contract.ordering is RuntimeEntryOrdering.DECLARED_INVENTORY:
        if paths != contract.declared_inventory:
            if len(paths) != len(contract.declared_inventory):
                raise _error("entry cardinality mismatch", A1FailureCode.CARDINALITY_FAILURE)
            raise _error("declared entry order is invalid", A1FailureCode.SCHEMA_FAILURE)
    else:
        raise _error("unsupported entry ordering", A1FailureCode.SCHEMA_FAILURE)
    if paths != observation.authority.expected_inventory:
        raise _error("authority inventory mismatch", A1FailureCode.CARDINALITY_FAILURE)
    return observation


def _future_contract_unavailable() -> RuntimeObservationValidationError:
    return _error(
        "future package observation contract is unavailable",
        A1FailureCode.CONTRACT_UNAVAILABLE,
    )


def _future_contract_schema_error() -> RuntimeObservationValidationError:
    return _error(
        "unsupported future package observation contract metadata",
        A1FailureCode.SCHEMA_FAILURE,
    )


def _resolve_future_package_governing_contract(
) -> tuple[RuntimeObservationContract, FuturePackageContractAuthority]:
    try:
        source = get_source_contract("S21")
    except KeyError as error:
        raise _future_contract_unavailable() from error
    except (AttributeError, TypeError, ValueError) as error:
        raise _future_contract_schema_error() from error

    try:
        authority = get_future_package_contract_authority()
    except KeyError as error:
        raise _future_contract_unavailable() from error
    except (AttributeError, TypeError, ValueError) as error:
        raise _future_contract_schema_error() from error

    try:
        contract = source.runtime_observation_contract
        if (
            source.contract_id != "S21"
            or source.category is not SourceCategory.RUNTIME_OBSERVATION
            or type(contract) is not RuntimeObservationContract
            or type(authority) is not FuturePackageContractAuthority
        ):
            raise TypeError("future package governing metadata has invalid carriers")
        contract.__post_init__()
        authority.__post_init__()
        if (
            contract.runtime_contract_version != 2
            or contract.role is not authority.role
            or contract.declared_inventory != authority.declared_inventory
            or contract.ordering is not authority.ordering
            or contract.expected_cardinality != authority.expected_cardinality
            or contract.manifest_path != authority.manifest_path
            or contract.prohibited_paths != authority.prohibited_paths
            or contract.allow_nested_declared_paths
            is not authority.allow_nested_declared_paths
            or contract.future_package_contract_authority is not authority
        ):
            raise ValueError("future package governing metadata disagrees")
    except (AttributeError, TypeError, ValueError) as error:
        raise _future_contract_schema_error() from error
    return contract, authority


def _validate_future_package_observation(
    observation: RuntimePackageObservation,
) -> None:
    if type(observation) is not RuntimePackageObservation:
        raise TypeError("observation must be an exact RuntimePackageObservation")

    validate_runtime_package_observation(observation)
    if (
        observation.source_id != "S21"
        or observation.role is not RuntimeObservationRole.FUTURE_TEMPORAL_PACKAGE
    ):
        raise _error(
            "future package observation binding mismatch",
            A1FailureCode.BINDING_FAILURE,
        )

    _, authority = _resolve_future_package_governing_contract()
    observed_identity = observation.authority.package_contract_identity
    observed_version = observation.authority.package_contract_version
    if (
        type(observed_identity) is not type(authority.contract_identity)
        or observed_identity != authority.contract_identity
        or type(observed_version) is not type(authority.contract_version)
        or observed_version != authority.contract_version
    ):
        raise _error(
            "future package contract authority mismatch",
            A1FailureCode.PROVENANCE_FAILURE,
        )


@dataclass(frozen=True)
class ValidatedFuturePackageObservation:
    observation: RuntimePackageObservation

    def __post_init__(self) -> None:
        _validate_future_package_observation(self.observation)


def validate_future_package_observation(
    observation: RuntimePackageObservation,
) -> ValidatedFuturePackageObservation:
    return ValidatedFuturePackageObservation(observation)


def _metadata_from_stat(
    value: os.stat_result,
    *,
    include_size: bool,
) -> _FilesystemMetadata:
    try:
        metadata = _FilesystemMetadata(
            file_type=stat.S_IFMT(value.st_mode),
            device_identifier=value.st_dev,
            file_identifier=value.st_ino,
            size=value.st_size if include_size else None,
            mtime_ns=value.st_mtime_ns,
        )
    except (AttributeError, TypeError, ValueError) as error:
        raise _error(
            "required filesystem metadata is unavailable",
            A1FailureCode.UNSUPPORTED_EVIDENCE,
        ) from error
    _validate_metadata(metadata, include_size=include_size)
    return metadata


def _validate_metadata(
    metadata: object,
    *,
    include_size: bool,
) -> _FilesystemMetadata:
    if type(metadata) is not _FilesystemMetadata:
        raise _error(
            "filesystem metadata has an unsupported representation",
            A1FailureCode.UNSUPPORTED_EVIDENCE,
        )
    required = (
        metadata.file_type,
        metadata.device_identifier,
        metadata.file_identifier,
        metadata.mtime_ns,
    )
    if any(type(value) is not int for value in required):
        raise _error(
            "filesystem metadata must contain exact integers",
            A1FailureCode.UNSUPPORTED_EVIDENCE,
        )
    if include_size:
        if type(metadata.size) is not int or metadata.size < 0:
            raise _error(
                "file size must be an exact nonnegative integer",
                A1FailureCode.UNSUPPORTED_EVIDENCE,
            )
    elif metadata.size is not None:
        raise _error(
            "root metadata must not include size",
            A1FailureCode.UNSUPPORTED_EVIDENCE,
        )
    return metadata


def _snapshot_root_metadata(path: Path) -> _FilesystemMetadata:
    metadata = _metadata_from_stat(path.lstat(), include_size=False)
    if not stat.S_ISDIR(metadata.file_type) or stat.S_ISLNK(metadata.file_type):
        raise _error(
            "package root must be a nonsymlink directory",
            A1FailureCode.UNSUPPORTED_EVIDENCE,
        )
    return metadata


def _classify_entry(entry: os.DirEntry[str]) -> _ClassifiedEntry:
    metadata = _metadata_from_stat(entry.stat(follow_symlinks=False), include_size=True)
    return _ClassifiedEntry(relative_path=entry.name, file_type=metadata.file_type)


def _scan_complete_tree(package_root: Path) -> tuple[tuple[str, ...], tuple[str, ...]]:
    files: list[str] = []
    directories: list[str] = []
    discovered: set[str] = set()

    def scan(directory: Path, prefix: str) -> None:
        with os.scandir(directory) as entries:
            for entry in entries:
                classified = _classify_entry(entry)
                relative_path = (
                    f"{prefix}/{classified.relative_path}"
                    if prefix
                    else classified.relative_path
                )
                if relative_path in discovered:
                    raise _error(
                        "duplicate filesystem path",
                        A1FailureCode.CONFLICT_FAILURE,
                    )
                discovered.add(relative_path)
                file_type = classified.file_type
                if stat.S_ISLNK(file_type):
                    raise _error(
                        "symlink evidence is unsupported",
                        A1FailureCode.UNSUPPORTED_EVIDENCE,
                    )
                if stat.S_ISDIR(file_type):
                    directories.append(relative_path)
                    scan(Path(entry.path), relative_path)
                elif stat.S_ISREG(file_type):
                    files.append(relative_path)
                else:
                    raise _error(
                        "special filesystem evidence is unsupported",
                        A1FailureCode.UNSUPPORTED_EVIDENCE,
                    )

    scan(package_root, "")
    key = lambda value: value.encode("utf-8")
    return tuple(sorted(files, key=key)), tuple(sorted(directories, key=key))


def _read_file_evidence(path: Path) -> _FileEvidence:
    pre_metadata = _metadata_from_stat(path.lstat(), include_size=True)
    if not stat.S_ISREG(pre_metadata.file_type) or stat.S_ISLNK(pre_metadata.file_type):
        raise _error(
            "artifact must be a nonsymlink regular file",
            A1FailureCode.UNSUPPORTED_EVIDENCE,
        )
    flags = os.O_RDONLY
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    descriptor = os.open(path, flags)
    try:
        descriptor_metadata = _metadata_from_stat(os.fstat(descriptor), include_size=True)
        chunks: list[bytes] = []
        while True:
            chunk = os.read(descriptor, 1024 * 1024)
            if not chunk:
                break
            chunks.append(chunk)
        content_bytes = b"".join(chunks)
    finally:
        os.close(descriptor)
    post_metadata = _metadata_from_stat(path.lstat(), include_size=True)
    evidence = _FileEvidence(
        metadata=pre_metadata,
        pre_metadata=pre_metadata,
        descriptor_metadata=descriptor_metadata,
        post_metadata=post_metadata,
        content_bytes=content_bytes,
    )
    return evidence


def _validate_file_evidence(evidence: object) -> _FileEvidence:
    if type(evidence) is not _FileEvidence or type(evidence.content_bytes) is not bytes:
        raise _error(
            "file evidence has an unsupported representation",
            A1FailureCode.UNSUPPORTED_EVIDENCE,
        )
    metadata = _validate_metadata(evidence.metadata, include_size=True)
    pre = _validate_metadata(evidence.pre_metadata, include_size=True)
    descriptor = _validate_metadata(evidence.descriptor_metadata, include_size=True)
    post = _validate_metadata(evidence.post_metadata, include_size=True)
    if not all(stat.S_ISREG(value.file_type) for value in (metadata, pre, descriptor, post)):
        raise _error(
            "artifact metadata is not regular-file evidence",
            A1FailureCode.UNSUPPORTED_EVIDENCE,
        )
    if metadata != pre or pre != descriptor or descriptor != post:
        raise _error(
            "file metadata changed during acquisition",
            A1FailureCode.UNSUPPORTED_EVIDENCE,
        )
    if metadata.size != len(evidence.content_bytes):
        raise _error(
            "file size changed during acquisition",
            A1FailureCode.UNSUPPORTED_EVIDENCE,
        )
    return evidence


def _allowed_directories(expected_paths: tuple[str, ...]) -> tuple[str, ...]:
    allowed: set[str] = set()
    for path in expected_paths:
        components = path.split("/")
        for end in range(1, len(components)):
            allowed.add("/".join(components[:end]))
    return tuple(sorted(allowed, key=lambda value: value.encode("utf-8")))


def _acquire_tree_pass(
    package_root: Path,
    expected_paths: tuple[str, ...],
    allowed_directories: tuple[str, ...],
) -> _TreePass:
    files, directories = _scan_complete_tree(package_root)
    expected_file_set = set(expected_paths)
    expected_directory_set = set(allowed_directories)
    discovered_paths = set(files) | set(directories)
    for relative_path in allowed_directories:
        if relative_path in discovered_paths and relative_path not in directories:
            raise _error(
                "required runtime parent is not a directory",
                A1FailureCode.UNSUPPORTED_EVIDENCE,
            )
    for relative_path in expected_paths:
        if relative_path not in discovered_paths:
            raise _error(
                "declared runtime artifact is absent",
                A1FailureCode.CARDINALITY_FAILURE,
            )
        if relative_path not in files:
            raise _error(
                "declared runtime artifact is not a regular file",
                A1FailureCode.UNSUPPORTED_EVIDENCE,
            )
    for relative_path in allowed_directories:
        if relative_path not in discovered_paths:
            raise _error(
                "required runtime parent directory is absent",
                A1FailureCode.CARDINALITY_FAILURE,
            )
    if set(files) != expected_file_set or set(directories) != expected_directory_set:
        raise _error(
            "runtime package inventory does not match its authority",
            A1FailureCode.CARDINALITY_FAILURE,
        )
    evidence = tuple(
        _validate_file_evidence(_read_file_evidence(package_root / relative_path))
        for relative_path in expected_paths
    )
    return _TreePass(files=files, directories=directories, evidence=evidence)


def _validate_complete_builder_contract(contract: object) -> None:
    if type(contract) is not RuntimeObservationContract:
        raise TypeError("runtime contract must have the exact domain type")
    _validate_supported_runtime_contract_version(
        contract.role,
        contract.runtime_contract_version,
    )

    entry_contract = contract.entry_contract
    if type(entry_contract) is not RuntimeEntryContract:
        raise TypeError("entry contract must have the exact domain type")
    if entry_contract.contract_version != 1:
        raise ValueError("entry contract version is unsupported")
    if type(entry_contract.path_contract) is not RuntimePathContract:
        raise TypeError("path contract must have the exact domain type")
    _validate_runtime_path_boolean_carriers(entry_contract.path_contract)

    authority_requirement = contract.authority_requirement
    if type(authority_requirement) is not RuntimeAuthorityRequirement:
        raise TypeError("authority requirement must have the exact domain type")
    if authority_requirement.authority_contract_version != 1:
        raise ValueError("authority contract version is unsupported")

    mutation_evidence = contract.mutation_evidence_contract
    if type(mutation_evidence) is not RuntimeMutationEvidenceContract:
        raise TypeError("mutation evidence must have the exact domain type")
    if (
        contract.mutation_policy
        is not RuntimeMutationDetectionPolicy.PORTABLE_TWO_PASS_SNAPSHOT_V1
    ):
        raise ValueError("runtime mutation policy is unsupported")

    filesystem_policy = contract.filesystem_evidence_policy
    if type(filesystem_policy) is not RuntimeFilesystemEvidencePolicy:
        raise TypeError("filesystem policy must have the exact domain type")

    pair_contract = contract.pair_contract
    if pair_contract is not None and type(pair_contract) is not RuntimePairCompatibilityContract:
        raise TypeError("pair contract must have the exact domain type")

    entry_contract.path_contract.__post_init__()
    entry_contract.__post_init__()
    authority_requirement.__post_init__()
    mutation_evidence.__post_init__()
    filesystem_policy.__post_init__()
    if pair_contract is not None:
        pair_contract.__post_init__()
    contract.__post_init__()

    if contract.inventory_source is RuntimeInventorySource.AUTHORITY_QUALIFIED_INVOCATION:
        if contract.prohibited_paths:
            raise ValueError("invocation runtime contract must not prohibit paths")
    elif contract.inventory_source is RuntimeInventorySource.STATIC_DECLARED:
        if (
            contract.manifest_path is None
            or contract.manifest_path not in contract.declared_inventory
        ):
            raise ValueError("static runtime manifest binding is unsupported")
    else:
        raise ValueError("runtime inventory source is unsupported")


def _validate_builder_contract(contract: object) -> None:
    try:
        _validate_complete_builder_contract(contract)
    except RuntimeObservationValidationError:
        raise
    except (AttributeError, KeyError, TypeError, ValueError) as error:
        raise _error(
            "unsupported runtime observation contract metadata",
            A1FailureCode.SCHEMA_FAILURE,
        ) from error


def build_runtime_package_observation(
    source_id: str,
    authority: RuntimeObservationAuthority,
    package_root: Path,
) -> RuntimePackageObservation:
    if type(source_id) is not str or not source_id:
        raise TypeError("source_id must be a nonempty exact string")
    if type(authority) is not RuntimeObservationAuthority:
        raise TypeError("authority must be an exact RuntimeObservationAuthority")
    if not isinstance(package_root, Path):
        raise TypeError("package_root must be a pathlib.Path")

    contract = _resolve_runtime_contract(source_id)
    _validate_builder_contract(contract)
    validate_runtime_observation_authority(source_id, authority)
    expected_paths = (
        authority.expected_inventory
        if contract.inventory_source is RuntimeInventorySource.AUTHORITY_QUALIFIED_INVOCATION
        else contract.declared_inventory
    )
    allowed_directories = _allowed_directories(expected_paths)

    try:
        root_one = _validate_metadata(
            _snapshot_root_metadata(package_root),
            include_size=False,
        )
        pass_one = _acquire_tree_pass(package_root, expected_paths, allowed_directories)
        root_two = _validate_metadata(
            _snapshot_root_metadata(package_root),
            include_size=False,
        )
        if root_one != root_two:
            raise _error(
                "package root changed between passes",
                A1FailureCode.UNSUPPORTED_EVIDENCE,
            )
        try:
            pass_two = _acquire_tree_pass(package_root, expected_paths, allowed_directories)
        except RuntimeObservationValidationError as error:
            if error.failure_code is A1FailureCode.CARDINALITY_FAILURE:
                raise _error(
                    "runtime inventory changed between passes",
                    A1FailureCode.UNSUPPORTED_EVIDENCE,
                ) from error
            raise
    except (PermissionError, FileNotFoundError, OSError) as error:
        raise _error(
            "filesystem evidence could not be acquired",
            A1FailureCode.UNSUPPORTED_EVIDENCE,
        ) from error

    if pass_one.files != pass_two.files or pass_one.directories != pass_two.directories:
        raise _error(
            "runtime inventory changed between passes",
            A1FailureCode.UNSUPPORTED_EVIDENCE,
        )

    pass_one_entries: list[PackageTreeEntry] = []
    for relative_path, first, second in zip(
        expected_paths,
        pass_one.evidence,
        pass_two.evidence,
        strict=True,
    ):
        first = _validate_file_evidence(first)
        second = _validate_file_evidence(second)
        first_digest = hashlib.sha256(first.content_bytes).hexdigest()
        second_digest = hashlib.sha256(second.content_bytes).hexdigest()
        if (
            first.metadata != second.metadata
            or first.content_bytes != second.content_bytes
            or len(first.content_bytes) != len(second.content_bytes)
            or first_digest != second_digest
        ):
            raise _error(
                "artifact evidence changed between passes",
                A1FailureCode.UNSUPPORTED_EVIDENCE,
            )
        try:
            pass_one_entries.append(
                PackageTreeEntry(
                    relative_path=relative_path,
                    byte_count=len(first.content_bytes),
                    sha256=first_digest,
                    content_bytes=first.content_bytes,
                )
            )
        except (TypeError, ValueError) as error:
            raise _error(
                "runtime entry is internally inconsistent",
                A1FailureCode.VALUE_FAILURE,
            ) from error

    observation = RuntimePackageObservation(
        source_id=source_id,
        runtime_contract_version=contract.runtime_contract_version,
        role=contract.role,
        authority=authority,
        entries=tuple(pass_one_entries),
    )
    return validate_runtime_package_observation(observation)
