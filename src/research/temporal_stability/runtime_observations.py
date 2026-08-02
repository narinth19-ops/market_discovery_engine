from __future__ import annotations

from dataclasses import dataclass
import hashlib
import re

from .source_contract_domain import (
    A1FailureCode,
    RuntimeEntryOrdering,
    RuntimeInventorySource,
    RuntimeObservationContract,
    RuntimeObservationRole,
    RuntimePathContract,
    SourceCategory,
)
from .source_contract_registry import get_source_contract, get_source_contracts


__all__ = (
    "PackageTreeEntry",
    "RuntimeObservationAuthority",
    "RuntimeObservationValidationError",
    "RuntimePackageObservation",
    "validate_runtime_observation_authority",
    "validate_runtime_package_observation",
)


_PREFIXED_SHA256 = re.compile(r"sha256:[0-9a-f]{64}\Z")
_RAW_SHA256 = re.compile(r"[0-9a-f]{64}\Z")
_MESSAGE_OMITTED = object()


def _require_positive_integer(value: object, field_name: str) -> None:
    if type(value) is not int or value < 1:
        raise ValueError(f"{field_name} must be an exact positive integer")


def _require_prefixed_sha256(value: object, field_name: str) -> None:
    if type(value) is not str or _PREFIXED_SHA256.fullmatch(value) is None:
        raise ValueError(f"{field_name} must be a prefixed lowercase SHA-256")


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

    def __post_init__(self) -> None:
        _require_positive_integer(
            self.authority_contract_version,
            "authority_contract_version",
        )
        _require_positive_integer(
            self.package_contract_version,
            "package_contract_version",
        )
        for field_name in (
            "execution_identity",
            "scientific_run_identity",
            "implementation_identity",
            "package_instance_identity",
            "generation_provenance_identity",
            "package_contract_identity",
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


def _error(message: str, failure_code: A1FailureCode) -> RuntimeObservationValidationError:
    return RuntimeObservationValidationError(message, failure_code=failure_code)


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
    contract = _resolve_runtime_contract(source_id)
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
