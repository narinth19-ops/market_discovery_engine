from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import re
from dataclasses import dataclass, InitVar
from typing import Any

from src.research.temporal_stability.source_authority import (
    ValidatedAuthorityResult,
)
from src.research.temporal_stability.source_contract_domain import (
    A1FailureCode,
    FieldContract,
    PhysicalSchemaContract,
)
from src.research.temporal_stability.source_contract_registry import (
    get_contract_version,
    get_source_contract,
)


_INTEGER_PATTERN = re.compile(r"(?:0|-?[1-9][0-9]*)\Z")
_FLOAT_PATTERN = re.compile(
    r"[+-]?(?:(?:0|[1-9][0-9]*)(?:\.[0-9]+)?|\.[0-9]+)"
    r"(?:[eE][+-]?(?:0|[1-9][0-9]*))?\Z"
)
_RAW_SHA256_PATTERN = re.compile(r"[0-9a-f]{64}\Z")
_PREFIXED_SHA256_PATTERN = re.compile(r"sha256:[0-9a-f]{64}\Z")
_PHYSICAL_DATASET_TOKEN = object()


class PhysicalSchemaValidationError(ValueError):
    def __init__(
        self,
        message: str,
        *,
        failure_code: A1FailureCode,
    ) -> None:
        super().__init__(message)
        self.failure_code = failure_code


@dataclass(frozen=True)
class ValidatedPhysicalDataset:
    source_id: str
    raw_bytes: bytes
    sha256: str
    byte_count: int
    authority_type: str
    contract_version: int
    source_schema_version: int
    format: str
    field_names: tuple[str, ...]
    rows: tuple[tuple[object, ...], ...]
    _token: InitVar[object] = _PHYSICAL_DATASET_TOKEN

    def __post_init__(self, _token: object) -> None:
        if _token is not _PHYSICAL_DATASET_TOKEN:
            raise ValueError(
                "ValidatedPhysicalDataset must originate from physical schema validation"
            )

        if hashlib.sha256(self.raw_bytes).hexdigest() != self.sha256:
            raise ValueError(
                "physical dataset digest does not match raw bytes"
            )

        if len(self.raw_bytes) != self.byte_count:
            raise ValueError(
                "physical dataset byte count does not match raw bytes"
            )

        try:
            contract = get_source_contract(self.source_id)
        except KeyError as error:
            raise ValueError(
                "unknown physical dataset source binding"
            ) from error

        if self.authority_type != contract.authority.authority_type:
            raise ValueError(
                "physical dataset authority binding mismatch"
            )

        if self.contract_version != get_contract_version():
            raise ValueError(
                "physical dataset contract version mismatch"
            )

        if (
            contract.authority.source_schema_version
            != self.source_schema_version
        ):
            raise ValueError(
                "physical dataset schema version mismatch"
            )


@dataclass(frozen=True)
class ImmutableJSONArray:
    items: tuple[object, ...]

    def __post_init__(self) -> None:
        if type(self.items) is not tuple:
            raise TypeError("immutable JSON array items must be an exact tuple")
        for item in self.items:
            _validate_immutable_json_value(item)


@dataclass(frozen=True)
class ImmutableJSONObject:
    items: tuple[tuple[str, object], ...]

    def __post_init__(self) -> None:
        if type(self.items) is not tuple:
            raise TypeError("immutable JSON object items must be an exact tuple")
        observed_keys: set[str] = set()
        for entry in self.items:
            if type(entry) is not tuple or len(entry) != 2:
                raise TypeError(
                    "immutable JSON object entries must be exact two-item tuples"
                )
            key, value = entry
            if type(key) is not str:
                raise TypeError("immutable JSON object keys must be exact strings")
            if key in observed_keys:
                raise ValueError("immutable JSON object keys must be unique")
            observed_keys.add(key)
            _validate_immutable_json_value(value)


class _JSONObjectPairs(list[tuple[str, Any]]):
    pass


def _validate_immutable_json_value(value: object) -> None:
    if value is None or type(value) in {bool, int, str}:
        return
    if type(value) is float:
        if not math.isfinite(value):
            raise ValueError("immutable JSON float must be finite")
        return
    if isinstance(value, (ImmutableJSONArray, ImmutableJSONObject)):
        return
    raise TypeError("unsupported immutable JSON value")


def _fail(message: str, failure_code: A1FailureCode) -> None:
    raise PhysicalSchemaValidationError(
        message,
        failure_code=failure_code,
    )


def _validate_input_and_binding(
    authority: ValidatedAuthorityResult,
) -> tuple[PhysicalSchemaContract, int]:
    if not isinstance(authority, ValidatedAuthorityResult):
        raise TypeError("input must be a ValidatedAuthorityResult")

    try:
        contract = get_source_contract(authority.source_id)
    except KeyError:
        _fail("unknown source authority", A1FailureCode.BINDING_FAILURE)

    schema = contract.physical_schema
    schema_version = contract.authority.source_schema_version
    if schema is None:
        _fail(
            "physical schema evidence is not available",
            A1FailureCode.NON_EVALUABLE_UNTIL_EVIDENCE_EXISTS,
        )

    if schema_version is None:
        _fail(
            "source schema version is unavailable",
            A1FailureCode.SCHEMA_FAILURE,
        )

    if (
        authority.authority_type != contract.authority.authority_type
        or authority.contract_version != get_contract_version()
        or authority.validation_state != "VALIDATED"
    ):
        _fail("authority binding mismatch", A1FailureCode.BINDING_FAILURE)

    observed_digest = hashlib.sha256(authority.raw_bytes).hexdigest()
    if observed_digest != authority.sha256:
        _fail("source digest mismatch", A1FailureCode.AUTHORITY_FAILURE)

    return schema, schema_version


def _decode_text(
    raw_bytes: bytes,
    schema: PhysicalSchemaContract,
) -> str:
    serialization = schema.serialization
    if serialization.encoding != "UTF-8":
        _fail("unsupported encoding contract", A1FailureCode.ENCODING_FAILURE)
    if raw_bytes.startswith(b"\xef\xbb\xbf"):
        _fail("UTF-8 BOM is prohibited", A1FailureCode.ENCODING_FAILURE)
    try:
        text = raw_bytes.decode("utf-8", errors="strict")
    except UnicodeDecodeError as error:
        raise PhysicalSchemaValidationError(
            "invalid UTF-8",
            failure_code=A1FailureCode.ENCODING_FAILURE,
        ) from error

    if "\r" in text:
        _fail("newline policy requires LF", A1FailureCode.ENCODING_FAILURE)
    if serialization.final_newline and not text.endswith("\n"):
        _fail("final newline is required", A1FailureCode.ENCODING_FAILURE)
    if not serialization.final_newline and text.endswith("\n"):
        _fail("final newline is prohibited", A1FailureCode.ENCODING_FAILURE)
    return text


def _parse_integer(token: str, field: FieldContract) -> int:
    if _INTEGER_PATTERN.fullmatch(token) is None:
        _fail(
            f"noncanonical integer for {field.name}",
            A1FailureCode.VALUE_FAILURE,
        )
    return int(token)


def _parse_float(token: str, field: FieldContract) -> float:
    if _FLOAT_PATTERN.fullmatch(token) is None:
        _fail(
            f"noncanonical float for {field.name}",
            A1FailureCode.VALUE_FAILURE,
        )
    value = float(token)
    if field.finite_policy == "FINITE_ONLY" and not math.isfinite(value):
        _fail(
            f"nonfinite value for {field.name}",
            A1FailureCode.VALUE_FAILURE,
        )
    return value


def _check_range(value: int | float, field: FieldContract) -> None:
    constraint = field.range_constraint
    valid = True
    if constraint == ">=0":
        valid = value >= 0
    elif constraint == ">=1":
        valid = value >= 1
    elif constraint == "0<=value<=1":
        valid = 0 <= value <= 1
    elif constraint == "2016<=value<=2026":
        valid = 2016 <= value <= 2026
    elif constraint is not None:
        _fail(
            f"unsupported range contract for {field.name}",
            A1FailureCode.SCHEMA_FAILURE,
        )
    if not valid:
        _fail(
            f"value outside range for {field.name}",
            A1FailureCode.VALUE_FAILURE,
        )


def _freeze_json(value: Any) -> object:
    if isinstance(value, _JSONObjectPairs):
        return ImmutableJSONObject(
            tuple((key, _freeze_json(item)) for key, item in value)
        )
    if isinstance(value, dict):
        return ImmutableJSONObject(
            tuple((key, _freeze_json(item)) for key, item in value.items())
        )
    if isinstance(value, list):
        return ImmutableJSONArray(tuple(_freeze_json(item) for item in value))
    _validate_immutable_json_value(value)
    return value


def _parse_json_text(token: str, field: FieldContract) -> object:
    try:
        value = json.loads(
            token,
            object_pairs_hook=_JSONObjectPairs,
            parse_constant=lambda constant: _fail(
                f"nonfinite JSON value for {field.name}",
                A1FailureCode.VALUE_FAILURE,
            ),
        )
    except (json.JSONDecodeError, TypeError) as error:
        raise PhysicalSchemaValidationError(
            f"invalid JSON text for {field.name}",
            failure_code=A1FailureCode.VALUE_FAILURE,
        ) from error
    return _freeze_json(value)


def _parse_csv_scalar(token: str, field: FieldContract) -> object:
    if token == "":
        if field.nullable:
            return None
        _fail(
            f"null is prohibited for {field.name}",
            A1FailureCode.VALUE_FAILURE,
        )

    if field.enum_values:
        if token not in field.enum_values:
            _fail(
                f"value outside enum for {field.name}",
                A1FailureCode.VALUE_FAILURE,
            )
        return token

    scalar_domain = field.scalar_domain
    if field.physical_type == "INTEGER" or scalar_domain in {
        "Integer",
        "Year",
        "PositiveInteger",
        "NonNegativeInteger",
    }:
        value: object = _parse_integer(token, field)
    elif field.physical_type == "FLOAT" or "Binary64" in scalar_domain:
        value = _parse_float(token, field)
    elif scalar_domain == "Boolean":
        if token not in {"True", "False"}:
            _fail(
                f"noncanonical boolean for {field.name}",
                A1FailureCode.VALUE_FAILURE,
            )
        value = token == "True"
    elif scalar_domain == "SHA256":
        pattern = (
            _PREFIXED_SHA256_PATTERN
            if field.lexical_grammar.startswith("sha256:")
            else _RAW_SHA256_PATTERN
        )
        if pattern.fullmatch(token) is None:
            _fail(
                f"noncanonical digest for {field.name}",
                A1FailureCode.VALUE_FAILURE,
            )
        value = token
    elif scalar_domain == "CanonicalJSONText":
        value = _parse_json_text(token, field)
    else:
        if "\x00" in token:
            _fail(
                f"invalid text for {field.name}",
                A1FailureCode.VALUE_FAILURE,
            )
        value = token

    if isinstance(value, (int, float)) and not isinstance(value, bool):
        _check_range(value, field)
    return value


def _validate_duplicate_keys(
    rows: tuple[tuple[object, ...], ...],
    schema: PhysicalSchemaContract,
) -> None:
    names = tuple(field.name for field in schema.fields)
    key_indexes = tuple(names.index(name) for name in schema.dataset.key)
    observed: dict[tuple[object, ...], tuple[object, ...]] = {}
    for row in rows:
        key = tuple(row[index] for index in key_indexes)
        if key in observed:
            kind = "identical" if observed[key] == row else "conflicting"
            _fail(
                f"duplicate {kind} physical key",
                A1FailureCode.CONFLICT_FAILURE,
            )
        observed[key] = row


def _validate_order(
    rows: tuple[tuple[object, ...], ...],
    schema: PhysicalSchemaContract,
) -> None:
    ordering = schema.dataset.ordering
    if ordering == ("source row order; non-scientific",):
        return

    names = tuple(field.name for field in schema.fields)
    selected: list[str] = []
    for rule in ordering:
        suffix = " ascending"
        if not rule.endswith(suffix):
            _fail("unsupported ordering contract", A1FailureCode.SCHEMA_FAILURE)
        label = rule.removesuffix(suffix).replace(" ", "_")
        if label in names:
            selected.append(label)
            continue

        key_matches = tuple(
            name
            for name in schema.dataset.key
            if name.startswith(f"{label}_")
        )
        matches = key_matches or tuple(
            name for name in names if name.startswith(f"{label}_")
        )
        if len(matches) != 1:
            _fail("ambiguous ordering contract", A1FailureCode.SCHEMA_FAILURE)
        selected.append(matches[0])

    indexes = tuple(names.index(name) for name in selected)
    keys = [tuple(row[index] for index in indexes) for row in rows]
    if keys != sorted(keys):
        _fail("physical row ordering is invalid", A1FailureCode.SCHEMA_FAILURE)


def _parse_csv(
    source_id: str,
    text: str,
    schema: PhysicalSchemaContract,
) -> tuple[tuple[object, ...], ...]:
    try:
        reader = csv.reader(io.StringIO(text, newline=""), strict=True)
        parsed = list(reader)
    except csv.Error as error:
        raise PhysicalSchemaValidationError(
            "malformed CSV",
            failure_code=A1FailureCode.SCHEMA_FAILURE,
        ) from error

    canonical_output = io.StringIO(newline="")
    canonical_writer = csv.writer(
        canonical_output,
        delimiter=",",
        quotechar='"',
        quoting=csv.QUOTE_MINIMAL,
        lineterminator="\n",
    )
    canonical_writer.writerows(parsed)
    if canonical_output.getvalue() != text:
        _fail(
            "CSV representation is not canonical",
            A1FailureCode.SCHEMA_FAILURE,
        )

    if not parsed:
        _fail("CSV header is missing", A1FailureCode.SCHEMA_FAILURE)
    expected_header = [field.name for field in schema.fields]
    if parsed[0] != expected_header:
        _fail("CSV header does not match schema", A1FailureCode.SCHEMA_FAILURE)

    typed_rows: list[tuple[object, ...]] = []
    for row_number, row in enumerate(parsed[1:], start=2):
        if len(row) != len(schema.fields):
            _fail(
                f"CSV row {row_number} has an invalid field count",
                A1FailureCode.SCHEMA_FAILURE,
            )
        typed_rows.append(
            tuple(
                _parse_csv_scalar(token, field)
                for token, field in zip(row, schema.fields, strict=True)
            )
        )

    rows = tuple(typed_rows)
    _validate_duplicate_keys(rows, schema)
    expected = schema.dataset.expected_cardinality
    if expected is not None and len(rows) != expected:
        _fail(
            "physical cardinality does not match schema",
            A1FailureCode.CARDINALITY_FAILURE,
        )
    _validate_order(rows, schema)
    return rows


def _object_pairs_to_dict(
    value: _JSONObjectPairs,
) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, item in value:
        if key in result:
            _fail("duplicate JSON property", A1FailureCode.SCHEMA_FAILURE)
        if isinstance(item, _JSONObjectPairs):
            item = _object_pairs_to_dict(item)
        elif isinstance(item, list):
            item = [
                _object_pairs_to_dict(element)
                if isinstance(element, _JSONObjectPairs)
                else element
                for element in item
            ]
        result[key] = item
    return result


def _validate_json_scalar(value: Any, field: FieldContract) -> object:
    if value is None:
        if field.nullable:
            return None
        _fail(
            f"null is prohibited for {field.name}",
            A1FailureCode.VALUE_FAILURE,
        )

    physical_type = field.physical_type
    valid = True
    if physical_type == "JSON_BOOLEAN":
        valid = isinstance(value, bool)
    elif physical_type == "JSON_STRING":
        valid = isinstance(value, str)
    elif physical_type == "JSON_OBJECT":
        valid = isinstance(value, dict)
    elif physical_type == "JSON_NUMBER":
        valid = isinstance(value, (int, float)) and not isinstance(value, bool)

    if not valid:
        _fail(
            f"invalid JSON scalar for {field.name}",
            A1FailureCode.VALUE_FAILURE,
        )
    if field.enum_values and value not in field.enum_values:
        _fail(
            f"value outside enum for {field.name}",
            A1FailureCode.VALUE_FAILURE,
        )
    if isinstance(value, float) and not math.isfinite(value):
        _fail(
            f"nonfinite value for {field.name}",
            A1FailureCode.VALUE_FAILURE,
        )
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        _check_range(value, field)
    return _freeze_json(value)


def _parse_json(
    text: str,
    schema: PhysicalSchemaContract,
) -> tuple[tuple[object, ...], ...]:
    document_text = text[:-1] if text.endswith("\n") else text
    try:
        pairs = json.loads(
            document_text,
            object_pairs_hook=_JSONObjectPairs,
            parse_constant=lambda constant: _fail(
                "nonfinite JSON value",
                A1FailureCode.VALUE_FAILURE,
            ),
        )
    except json.JSONDecodeError as error:
        raise PhysicalSchemaValidationError(
            "malformed JSON",
            failure_code=A1FailureCode.SCHEMA_FAILURE,
        ) from error
    if not isinstance(pairs, _JSONObjectPairs):
        _fail("JSON document must be an object", A1FailureCode.SCHEMA_FAILURE)

    observed_names = [name for name, _ in pairs]
    if len(set(observed_names)) != len(observed_names):
        _fail("duplicate JSON property", A1FailureCode.SCHEMA_FAILURE)
    expected_names = [field.name for field in schema.fields]
    if observed_names != expected_names:
        _fail(
            "JSON property inventory or ordering does not match schema",
            A1FailureCode.SCHEMA_FAILURE,
        )

    ordinary = _object_pairs_to_dict(pairs)
    canonical = json.dumps(
        ordinary,
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
        sort_keys=True,
    )
    if document_text != canonical:
        _fail("JSON representation is not canonical", A1FailureCode.SCHEMA_FAILURE)

    row = tuple(
        _validate_json_scalar(ordinary[field.name], field)
        for field in schema.fields
    )
    expected = schema.dataset.expected_cardinality
    if expected is not None and expected != 1:
        _fail(
            "JSON physical cardinality does not match schema",
            A1FailureCode.CARDINALITY_FAILURE,
        )
    return (row,)


def validate_physical_schema(
    authority: ValidatedAuthorityResult,
) -> ValidatedPhysicalDataset:
    schema, schema_version = _validate_input_and_binding(authority)
    text = _decode_text(authority.raw_bytes, schema)

    if schema.format == "CSV":
        rows = _parse_csv(authority.source_id, text, schema)
    elif schema.format == "JSON":
        rows = _parse_json(text, schema)
    else:
        _fail("unsupported physical format", A1FailureCode.SCHEMA_FAILURE)

    return ValidatedPhysicalDataset(
        source_id=authority.source_id,
        raw_bytes=authority.raw_bytes,
        sha256=authority.sha256,
        byte_count=authority.byte_count,
        authority_type=authority.authority_type,
        contract_version=authority.contract_version,
        source_schema_version=schema_version,
        format=schema.format,
        field_names=tuple(field.name for field in schema.fields),
        rows=rows,
        _token=_PHYSICAL_DATASET_TOKEN,
    )
