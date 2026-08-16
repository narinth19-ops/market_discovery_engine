from __future__ import annotations

import hashlib
import json
import math
import re
import struct
from collections import Counter
from dataclasses import dataclass
from typing import Callable, TypeVar

from src.research.temporal_stability.physical_dataset_identity import (
    get_physical_dataset_identity,
)
from src.research.temporal_stability.physical_schema_validation import (
    ImmutableJSONArray,
    ImmutableJSONObject,
    ValidatedPhysicalDataset,
)
from src.research.temporal_stability.source_contract_domain import (
    A1FailureCode,
    LogicalViewContract,
    LogicalViewDuplicateAction,
    LogicalViewEquality,
    LogicalViewFilterOperator,
    LogicalViewIdentityContract,
    LogicalViewIdentityPayload,
    LogicalViewInputKind,
    LogicalViewJoinKind,
    LogicalViewNullPolicy,
    LogicalViewOperation,
    LogicalViewOrderingDirection,
    LogicalViewOrderingMode,
    LogicalViewOutputPayloadKind,
    LogicalViewOutputPolicy,
)
from src.research.temporal_stability.source_contract_registry import (
    get_logical_views,
)


__all__ = (
    "LogicalViewValidationError",
    "ValidatedCohortView",
    "ValidatedLogicalView",
    "build_validated_cohort_view",
    "build_temporal_cohort_lineage_view",
    "build_temporal_cohort_parent_edge_view",
)


_RAW_SHA256 = re.compile(r"[0-9a-f]{64}\Z")
_PREFIXED_SHA256 = re.compile(r"sha256:[0-9a-f]{64}\Z")
_LOGICAL_VIEW_TOKEN = object()


class LogicalViewValidationError(ValueError):
    def __init__(
        self,
        message: str,
        *,
        failure_code: A1FailureCode,
    ) -> None:
        super().__init__(message)
        self.failure_code = failure_code


@dataclass(frozen=True)
class ValidatedLogicalView:
    view_id: str
    view_contract_version: int
    input_identities: tuple[tuple[str, str, str], ...]
    field_names: tuple[str, ...]
    records: tuple[tuple[object, ...], ...]
    record_count: int
    identity_count: int
    view_identity: str
    _token: object = _LOGICAL_VIEW_TOKEN

    def __post_init__(self) -> None:
        if self._token is not _LOGICAL_VIEW_TOKEN:
            raise ValueError(
                "ValidatedLogicalView must originate from logical view validation"
            )
        _validate_result(self)


@dataclass(frozen=True)
class ValidatedCohortView:
    view_id: str
    view_contract_version: int
    input_identities: tuple[tuple[str, str, str], ...]
    field_names: tuple[str, ...]
    records: tuple[tuple[object, ...], ...]
    record_count: int
    identity_count: int
    view_identity: str
    _token: object

    def __post_init__(self) -> None:
        if self._token is not _LOGICAL_VIEW_TOKEN:
            raise ValueError(
                "ValidatedCohortView must originate from logical view validation"
            )
        _validate_result(self)


_Result = TypeVar("_Result", ValidatedCohortView, ValidatedLogicalView)


def _fail(message: str, code: A1FailureCode) -> None:
    raise LogicalViewValidationError(message, failure_code=code)


def _is_deeply_immutable(value: object) -> bool:
    if isinstance(value, (str, bytes, int, float, bool, type(None))):
        return True
    if type(value) is ImmutableJSONObject:
        return all(
            _is_deeply_immutable(item_value)
            for _, item_value in value.items
        )
    if type(value) is ImmutableJSONArray:
        return all(_is_deeply_immutable(item) for item in value.items)
    if isinstance(value, tuple):
        return all(_is_deeply_immutable(item) for item in value)
    return False


def _validate_result(result: ValidatedCohortView | ValidatedLogicalView) -> None:
    if not isinstance(result.view_id, str) or not result.view_id:
        raise ValueError("view_id must be non-empty")
    if type(result.view_contract_version) is not int or result.view_contract_version < 1:
        raise ValueError("view_contract_version must be a positive exact integer")
    if (
        not isinstance(result.field_names, tuple)
        or not result.field_names
        or any(not isinstance(name, str) or not name for name in result.field_names)
        or len(set(result.field_names)) != len(result.field_names)
    ):
        raise ValueError("field_names must be unique immutable names")
    if not isinstance(result.records, tuple) or any(
        not isinstance(row, tuple)
        or len(row) != len(result.field_names)
        or not _is_deeply_immutable(row)
        for row in result.records
    ):
        raise ValueError("records must be deeply immutable complete rows")
    if type(result.record_count) is not int or result.record_count != len(result.records):
        raise ValueError("record_count must equal the record inventory")
    if type(result.identity_count) is not int or result.identity_count < 1:
        raise ValueError("identity_count must be a positive exact integer")
    if _PREFIXED_SHA256.fullmatch(result.view_identity) is None:
        raise ValueError("view_identity must be a canonical SHA-256 identity")
    if not isinstance(result.input_identities, tuple) or any(
        not isinstance(item, tuple)
        or len(item) != 3
        or any(not isinstance(part, str) or not part for part in item)
        for item in result.input_identities
    ):
        raise ValueError("input identities must be immutable triples")

    contract = _get_logical_view_contract(result.view_id)

    expected_identity = _view_identity(
        contract,
        result.input_identities,
        result.field_names,
        result.records,
    )

    if result.view_identity != expected_identity:
        raise ValueError(
            "view_identity does not match logical view payload"
        )


def _get_logical_view_contract(view_id: str) -> LogicalViewContract:
    try:
        return next(view for view in get_logical_views() if view.view_id == view_id)
    except StopIteration:
        _fail("logical-view contract is unavailable", A1FailureCode.SCHEMA_FAILURE)


def _require_physical(value: object) -> ValidatedPhysicalDataset:
    if type(value) is not ValidatedPhysicalDataset:
        raise TypeError("physical input must be a ValidatedPhysicalDataset")
    return value


def _require_cohort(value: object) -> ValidatedCohortView:
    if type(value) is not ValidatedCohortView:
        raise TypeError("cohort input must be a ValidatedCohortView")
    return value


def _field_indexes(field_names: tuple[str, ...]) -> dict[str, int]:
    if (
        not isinstance(field_names, tuple)
        or not field_names
        or len(set(field_names)) != len(field_names)
        or any(not isinstance(name, str) or not name for name in field_names)
    ):
        _fail("invalid physical field inventory", A1FailureCode.SCHEMA_FAILURE)
    return {name: index for index, name in enumerate(field_names)}


def _require_fields(indexes: dict[str, int], names: tuple[str, ...]) -> None:
    if any(name not in indexes for name in names):
        _fail("required logical-view field is missing", A1FailureCode.SCHEMA_FAILURE)


def _validate_physical_binding(
    dataset: ValidatedPhysicalDataset,
    expected_source_id: str,
) -> None:
    if dataset.source_id != expected_source_id:
        _fail("physical source binding mismatch", A1FailureCode.BINDING_FAILURE)
    if _RAW_SHA256.fullmatch(dataset.sha256) is None:
        _fail("physical content identity is invalid", A1FailureCode.PROVENANCE_FAILURE)
    if not isinstance(dataset.raw_bytes, bytes) or dataset.byte_count != len(dataset.raw_bytes):
        _fail("physical provenance is inconsistent", A1FailureCode.PROVENANCE_FAILURE)
    if not isinstance(dataset.rows, tuple) or any(
        not isinstance(row, tuple) or len(row) != len(dataset.field_names)
        for row in dataset.rows
    ):
        _fail("physical row representation is invalid", A1FailureCode.SCHEMA_FAILURE)


def _validate_contract_common(
    contract: LogicalViewContract,
    expected_view_id: str,
    operation: LogicalViewOperation,
) -> None:
    if contract.view_id != expected_view_id or contract.operation is not operation:
        _fail("logical-view registry binding mismatch", A1FailureCode.SCHEMA_FAILURE)
    if contract.output_policy is not LogicalViewOutputPolicy.PRESERVE_ALL_LEFT_SOURCE_FIELDS:
        _fail("unsupported output policy", A1FailureCode.SCHEMA_FAILURE)
    if any(
        action not in {
            LogicalViewDuplicateAction.REJECT,
            LogicalViewDuplicateAction.NOT_APPLICABLE,
        }
        for action in (
            contract.duplicate_policy.duplicate_key,
            contract.duplicate_policy.normalized_output_row,
            contract.duplicate_policy.conflicting_row,
        )
    ):
        _fail("unsupported duplicate policy", A1FailureCode.SCHEMA_FAILURE)


def _validate_builder_identity_contract(
    *,
    contract: LogicalViewContract,
    source_field_names: tuple[str, ...],
    identity_array: bool,
) -> None:
    identity = contract.identity_contract
    if identity_array:
        compatible = (
            identity.output_payload
            is LogicalViewIdentityPayload.ORDERED_CANDIDATE_IDENTITIES
            and identity.output_payload_kind
            is LogicalViewOutputPayloadKind.ORDERED_IDENTITY_ARRAY
            and identity.output_identity_field == "candidate"
            and not identity.complete_row_field_names
        )
    else:
        compatible = (
            identity.output_payload
            is LogicalViewIdentityPayload.ORDERED_COMPLETE_OUTPUT_ROWS
            and identity.output_payload_kind
            is LogicalViewOutputPayloadKind.ORDERED_COMPLETE_ROWS
            and identity.output_identity_field is None
            and identity.complete_row_field_names == source_field_names
        )
    if not compatible:
        _fail(
            "identity contract is incompatible with the dedicated builder",
            A1FailureCode.SCHEMA_FAILURE,
        )


def _build_membership_index(values):
    return frozenset(values)


def _validate_duplicate_keys(
    rows: tuple[tuple[object, ...], ...],
    indexes: dict[str, int],
    contract: LogicalViewContract,
) -> None:
    _require_fields(indexes, contract.logical_key)
    seen: dict[tuple[object, ...], tuple[object, ...]] = {}
    seen_rows: set[tuple[object, ...]] = set()
    for row in rows:
        key = tuple(row[indexes[field]] for field in contract.logical_key)
        if key in seen:
            _fail("duplicate or conflicting logical key", A1FailureCode.CONFLICT_FAILURE)
        if (
            row in seen_rows
            and contract.duplicate_policy.normalized_output_row
            is LogicalViewDuplicateAction.REJECT
        ):
            _fail("duplicate normalized output row", A1FailureCode.CONFLICT_FAILURE)
        seen[key] = row
        seen_rows.add(row)


def _ordering_key(
    row: tuple[object, ...],
    indexes: dict[str, int],
    contract: LogicalViewContract,
) -> tuple[object, ...]:
    parts: list[object] = []
    for term in contract.ordering:
        if term.direction is not LogicalViewOrderingDirection.ASCENDING:
            _fail("unsupported ordering direction", A1FailureCode.SCHEMA_FAILURE)
        _require_fields(indexes, (term.field,))
        value = row[indexes[term.field]]
        if value is None:
            if term.nulls is not LogicalViewNullPolicy.FIRST:
                _fail("null violates ordering contract", A1FailureCode.VALUE_FAILURE)
            parts.append((0, ""))
            continue
        if term.nulls is LogicalViewNullPolicy.FIRST:
            prefix = 1
        elif term.nulls is LogicalViewNullPolicy.NOT_APPLICABLE:
            prefix = 0
        else:
            _fail("unsupported null ordering", A1FailureCode.SCHEMA_FAILURE)
        if term.mode is LogicalViewOrderingMode.LEXICAL:
            if not isinstance(value, str):
                _fail("lexical ordering requires text", A1FailureCode.VALUE_FAILURE)
            parts.append((prefix, value))
        elif term.mode is LogicalViewOrderingMode.ORDINAL_MAPPING:
            mapping = dict(term.ordinal_mapping)
            if value not in mapping:
                _fail("unknown ordinal label", A1FailureCode.VALUE_FAILURE)
            parts.append((prefix, mapping[value]))
        else:
            _fail("unsupported ordering mode", A1FailureCode.SCHEMA_FAILURE)
    return tuple(parts)


def _sort_rows(
    rows: tuple[tuple[object, ...], ...],
    indexes: dict[str, int],
    contract: LogicalViewContract,
) -> tuple[tuple[object, ...], ...]:
    return tuple(sorted(rows, key=lambda row: _ordering_key(row, indexes, contract)))


def _physical_content_identity(
    dataset: ValidatedPhysicalDataset,
) -> str:
    return "sha256:" + dataset.sha256


def _validate_cohort_binding(
    cohort: ValidatedCohortView,
    expected_view_id: str,
) -> None:
    if cohort.view_id != expected_view_id:
        _fail("logical-view input binding mismatch", A1FailureCode.BINDING_FAILURE)
    if _PREFIXED_SHA256.fullmatch(cohort.view_identity) is None:
        _fail("logical-view content identity is invalid", A1FailureCode.PROVENANCE_FAILURE)


def _input_identities(
    contract: LogicalViewContract,
    sources: dict[str, ValidatedPhysicalDataset | ValidatedCohortView],
) -> tuple[tuple[str, str, str], ...]:
    identity = contract.identity_contract
    if identity.input_identity_order != contract.input_contract_ids:
        _fail("identity input ordering mismatch", A1FailureCode.SCHEMA_FAILURE)
    result: list[tuple[str, str, str]] = []
    for input_id, kind in zip(
        identity.input_identity_order,
        identity.input_kinds,
        strict=True,
    ):
        value = sources.get(input_id)
        if kind is LogicalViewInputKind.PHYSICAL_SOURCE:
            if type(value) is not ValidatedPhysicalDataset:
                _fail("physical identity binding mismatch", A1FailureCode.PROVENANCE_FAILURE)
            content_identity = _physical_content_identity(value)
        elif kind is LogicalViewInputKind.LOGICAL_VIEW:
            if type(value) is not ValidatedCohortView:
                _fail("view identity binding mismatch", A1FailureCode.PROVENANCE_FAILURE)
            content_identity = value.view_identity
        else:
            _fail("unsupported input identity kind", A1FailureCode.SCHEMA_FAILURE)
        result.append((input_id, kind.value, content_identity))
    return tuple(result)


def _typed_scalar(value: object) -> dict[str, object]:
    if value is None:
        return {"type": "NULL"}
    if type(value) is bool:
        return {"type": "BOOLEAN", "value": value}
    if type(value) is int:
        return {"type": "INTEGER", "value": str(value)}
    if type(value) is float:
        if not math.isfinite(value):
            _fail("nonfinite identity value", A1FailureCode.VALUE_FAILURE)
        encoded = struct.pack(">d", value).hex()
        return {"type": "FINITE_BINARY64", "value": encoded}
    if isinstance(value, str):
        return {"type": "UTF8_STRING", "value": value}
    if type(value) is ImmutableJSONObject:
        items = tuple(
            {"key": key, "typed_value": _typed_scalar(item)}
            for key, item in value.items
        )
        return {
            "type": "IMMUTABLE_JSON",
            "value": {"type": "OBJECT", "items": items},
        }
    if type(value) is ImmutableJSONArray:
        return {
            "type": "IMMUTABLE_JSON",
            "value": {
                "type": "ARRAY",
                "items": tuple(_typed_scalar(item) for item in value.items),
            },
        }
    _fail("unsupported immutable identity scalar", A1FailureCode.VALUE_FAILURE)


def _build_logical_view_identity_preimage(
    *,
    contract: LogicalViewIdentityContract,
    view_id: str,
    view_contract_version: int,
    input_identities: tuple[tuple[str, str, str], ...],
    field_names: tuple[str, ...],
    records: tuple[tuple[object, ...], ...],
) -> dict[str, object]:
    expected_inputs = tuple(
        (input_id, kind.value)
        for input_id, kind in zip(
            contract.input_identity_order,
            contract.input_kinds,
            strict=True,
        )
    )
    observed_inputs = tuple((item[0], item[1]) for item in input_identities)
    if observed_inputs != expected_inputs or any(
        _PREFIXED_SHA256.fullmatch(item[2]) is None for item in input_identities
    ):
        _fail("identity input binding mismatch", A1FailureCode.PROVENANCE_FAILURE)

    encoded_inputs = tuple(
        {
            "input_id": input_id,
            "input_kind": input_kind,
            "content_identity": content_identity,
        }
        for input_id, input_kind, content_identity in input_identities
    )
    if contract.output_payload is LogicalViewIdentityPayload.ORDERED_CANDIDATE_IDENTITIES:
        identity_field = contract.output_identity_field
        if (
            contract.output_payload_kind
            is not LogicalViewOutputPayloadKind.ORDERED_IDENTITY_ARRAY
            or identity_field is None
            or identity_field not in field_names
        ):
            _fail("identity-array contract mismatch", A1FailureCode.SCHEMA_FAILURE)
        index = field_names.index(identity_field)
        output_payload: dict[str, object] = {
            "payload_kind": "ORDERED_IDENTITY_ARRAY",
            "identity_field": identity_field,
            "items": tuple(_typed_scalar(row[index]) for row in records),
        }
    elif contract.output_payload is LogicalViewIdentityPayload.ORDERED_COMPLETE_OUTPUT_ROWS:
        if contract.output_payload_kind is not LogicalViewOutputPayloadKind.ORDERED_COMPLETE_ROWS:
            _fail("complete-row identity contract mismatch", A1FailureCode.SCHEMA_FAILURE)
        output_payload = {
            "payload_kind": "ORDERED_COMPLETE_ROWS",
            "field_names": field_names,
            "rows": tuple(
                tuple(_typed_scalar(value) for value in row) for row in records
            ),
        }
    else:
        _fail("unsupported identity payload", A1FailureCode.SCHEMA_FAILURE)
    return {
        "view_id": view_id,
        "view_contract_version": view_contract_version,
        "input_identities": encoded_inputs,
        "output_payload": output_payload,
    }


def _canonical_json_bytes(value: object) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")


def _view_identity(
    contract: LogicalViewContract,
    input_identities: tuple[tuple[str, str, str], ...],
    field_names: tuple[str, ...],
    records: tuple[tuple[object, ...], ...],
) -> str:
    preimage = _build_logical_view_identity_preimage(
        contract=contract.identity_contract,
        view_id=contract.view_id,
        view_contract_version=contract.view_contract_version,
        input_identities=input_identities,
        field_names=field_names,
        records=records,
    )
    return "sha256:" + hashlib.sha256(_canonical_json_bytes(preimage)).hexdigest()


def _validate_cardinality(
    contract: LogicalViewContract,
    source_count: int,
    rows: tuple[tuple[object, ...], ...],
    indexes: dict[str, int],
    expected_members: frozenset[object] | None = None,
) -> int:
    cardinality = contract.cardinality
    if (
        cardinality.source_record_count is not None
        and source_count != cardinality.source_record_count
    ):
        _fail("source cardinality mismatch", A1FailureCode.CARDINALITY_FAILURE)
    if len(rows) != cardinality.record_count:
        _fail("output cardinality mismatch", A1FailureCode.CARDINALITY_FAILURE)
    _require_fields(indexes, (cardinality.identity_field,))
    identity_index = indexes[cardinality.identity_field]
    identities = tuple(row[identity_index] for row in rows)
    identity_set = frozenset(identities)
    if len(identity_set) != cardinality.identity_count:
        _fail("identity cardinality mismatch", A1FailureCode.CARDINALITY_FAILURE)
    if expected_members is not None:
        if cardinality.forbid_nonmember_output and not identity_set <= expected_members:
            _fail("nonmember logical output", A1FailureCode.CARDINALITY_FAILURE)
        if cardinality.complete_coverage and identity_set != expected_members:
            _fail("logical-view coverage mismatch", A1FailureCode.CARDINALITY_FAILURE)
    if cardinality.per_identity_count is not None:
        counts = Counter(identities)
        if any(count != cardinality.per_identity_count for count in counts.values()):
            _fail("per-identity cardinality mismatch", A1FailureCode.CARDINALITY_FAILURE)
    return len(identity_set)


def _make_result(
    result_type: Callable[..., _Result],
    contract: LogicalViewContract,
    input_identities: tuple[tuple[str, str, str], ...],
    field_names: tuple[str, ...],
    rows: tuple[tuple[object, ...], ...],
    identity_count: int,
) -> _Result:
    return result_type(
        view_id=contract.view_id,
        view_contract_version=contract.view_contract_version,
        input_identities=input_identities,
        field_names=field_names,
        records=rows,
        record_count=len(rows),
        identity_count=identity_count,
        view_identity=_view_identity(contract, input_identities, field_names, rows),
        _token=_LOGICAL_VIEW_TOKEN,
    )


def build_validated_cohort_view(
    source: ValidatedPhysicalDataset,
) -> ValidatedCohortView:
    source = _require_physical(source)
    contract = _get_logical_view_contract("VALIDATED_COHORT_VIEW")
    _validate_contract_common(contract, "VALIDATED_COHORT_VIEW", LogicalViewOperation.FILTER)
    expected_source = contract.input_contract_ids[0]
    _validate_physical_binding(source, expected_source)
    indexes = _field_indexes(source.field_names)
    _validate_builder_identity_contract(
        contract=contract,
        source_field_names=source.field_names,
        identity_array=True,
    )
    filter_contract = contract.filter_contract
    if (
        filter_contract is None
        or filter_contract.input_id != expected_source
        or filter_contract.operator is not LogicalViewFilterOperator.EXACT_EQUAL
        or type(filter_contract.value) is not bool
    ):
        _fail("unsupported cohort filter contract", A1FailureCode.SCHEMA_FAILURE)
    _require_fields(
        indexes,
        (filter_contract.field,) + contract.logical_key + tuple(
            term.field for term in contract.ordering
        ),
    )
    filter_index = indexes[filter_contract.field]
    for row in source.rows:
        if type(row[filter_index]) is not bool:
            _fail("cohort filter value is not Boolean", A1FailureCode.VALUE_FAILURE)
    _validate_duplicate_keys(source.rows, indexes, contract)
    selected = tuple(
        row for row in source.rows
        if row[filter_index] is filter_contract.value
    )
    ordered = _sort_rows(selected, indexes, contract)
    identity_count = _validate_cardinality(
        contract,
        len(source.rows),
        ordered,
        indexes,
    )
    identities = _input_identities(contract, {expected_source: source})
    return _make_result(
        ValidatedCohortView,
        contract,
        identities,
        source.field_names,
        ordered,
        identity_count,
    )


def _build_join_view(
    *,
    view_id: str,
    source: ValidatedPhysicalDataset,
    cohort: ValidatedCohortView,
) -> ValidatedLogicalView:
    source = _require_physical(source)
    cohort = _require_cohort(cohort)
    contract = _get_logical_view_contract(view_id)
    _validate_contract_common(contract, view_id, LogicalViewOperation.INNER_JOIN)
    join = contract.join_contract
    if (
        join is None
        or join.join_kind is not LogicalViewJoinKind.INNER
        or join.equality is not LogicalViewEquality.EXACT_TYPED_EQUALITY
        or not join.filter_right_side_only
    ):
        _fail("unsupported join contract", A1FailureCode.SCHEMA_FAILURE)
    _validate_physical_binding(source, join.left_input_id)
    _validate_cohort_binding(cohort, join.right_input_id)
    source_indexes = _field_indexes(source.field_names)
    cohort_indexes = _field_indexes(cohort.field_names)
    _validate_builder_identity_contract(
        contract=contract,
        source_field_names=source.field_names,
        identity_array=False,
    )
    required_source_fields = (
        (join.left_field, contract.cardinality.identity_field)
        + contract.logical_key
        + tuple(term.field for term in contract.ordering)
    )
    _require_fields(source_indexes, required_source_fields)
    _require_fields(cohort_indexes, (join.right_field,))
    cohort_candidates = _build_membership_index(
        row[cohort_indexes[join.right_field]] for row in cohort.records
    )
    rows = tuple(
        row for row in source.rows
        if row[source_indexes[join.left_field]] in cohort_candidates
    )
    _validate_duplicate_keys(rows, source_indexes, contract)
    ordered = _sort_rows(rows, source_indexes, contract)
    identity_count = _validate_cardinality(
        contract,
        len(source.rows),
        ordered,
        source_indexes,
        cohort_candidates,
    )
    identities = _input_identities(
        contract,
        {join.left_input_id: source, join.right_input_id: cohort},
    )
    return _make_result(
        ValidatedLogicalView,
        contract,
        identities,
        source.field_names,
        ordered,
        identity_count,
    )


def build_temporal_cohort_lineage_view(
    source: ValidatedPhysicalDataset,
    cohort: ValidatedCohortView,
) -> ValidatedLogicalView:
    return _build_join_view(
        view_id="TEMPORAL_COHORT_LINEAGE_VIEW",
        source=source,
        cohort=cohort,
    )


def build_temporal_cohort_parent_edge_view(
    source: ValidatedPhysicalDataset,
    cohort: ValidatedCohortView,
) -> ValidatedLogicalView:
    return _build_join_view(
        view_id="TEMPORAL_COHORT_PARENT_EDGE_VIEW",
        source=source,
        cohort=cohort,
    )
