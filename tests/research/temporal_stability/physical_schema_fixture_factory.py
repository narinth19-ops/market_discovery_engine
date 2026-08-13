from __future__ import annotations

import csv
import hashlib
import io
import json

from src.research.temporal_stability.source_contract_registry import (
    get_source_contract,
)


def _digest(index: int) -> str:
    return "sha256:" + hashlib.sha256(
        f"fixture-{index}".encode()
    ).hexdigest()


def _numeric_from_range(field: object, index: int) -> object | None:
    constraint = field.range_constraint

    if constraint == ">=1":
        return 1 + index

    if constraint == ">=0":
        return index

    if constraint == "0<=value<=1":
        return 0.5

    if constraint == "2016<=value<=2026":
        return 2016 + (index % 11)

    return None


def _scalar(field: object, index: int) -> object:
    if field.enum_values:
        return field.enum_values[0]

    if field.scalar_domain == "Boolean":
        return "True"

    ranged = _numeric_from_range(field, index)
    if ranged is not None:
        return ranged

    if field.scalar_domain == "PositiveInteger":
        return 1

    if field.scalar_domain == "NonNegativeInteger":
        return 0

    if field.scalar_domain == "Year":
        return 2016

    if field.physical_type == "INTEGER":
        return 0

    if field.physical_type == "FLOAT":
        return 0.0

    if field.scalar_domain == "SHA256":
        return _digest(index)

    if field.scalar_domain == "CanonicalJSONText":
        return "{}"

    if field.physical_type == "JSON_BOOLEAN":
        return False

    if field.physical_type == "JSON_STRING":
        return "fixture"

    if field.physical_type == "JSON_OBJECT":
        return {}

    if field.physical_type == "JSON_NUMBER":
        return 0

    return f"fixture_{index:06d}"


def _key_value(field: object, index: int) -> object:
    name = field.name

    if field.scalar_domain == "SHA256":
        return _digest(index)

    if name == "member_ordinal":
        return index

    if name == "test_year":
        return 2016 + (index % 11)

    if name == "family_key" and field.enum_values:
        return field.enum_values[0]

    if name == "compared_field_ordinal":
        return index + 1

    if name.endswith("_sha256"):
        return _digest(index)

    return f"{name}_{index:06d}"


def _build_rows(source_id: str) -> list[list[object]]:
    schema = get_source_contract(source_id).physical_schema

    count = schema.dataset.expected_cardinality or 1
    key_fields = set(schema.dataset.key)

    rows: list[list[object]] = []

    for index in range(count):
        row: list[object] = []

        for field in schema.fields:
            if field.name in key_fields:
                value = _key_value(field, index)
            else:
                value = _scalar(field, index)

            row.append(value)

        rows.append(row)

    return _apply_ordering(schema, rows)


def _apply_ordering(schema: object, rows: list[list[object]]) -> list[list[object]]:
    ordering = schema.dataset.ordering

    if ordering == ("source row order; non-scientific",):
        return rows

    names = [
        field.name
        for field in schema.fields
    ]

    indexes: list[int] = []

    for rule in ordering:
        field_name = (
            rule
            .replace(" ascending", "")
            .replace(" ", "_")
        )

        matches = [
            name
            for name in names
            if name.startswith(field_name)
        ]

        if matches:
            indexes.append(names.index(matches[0]))

    return sorted(
        rows,
        key=lambda row: tuple(row[index] for index in indexes),
    )


def _csv_bytes(source_id: str) -> bytes:
    schema = get_source_contract(source_id).physical_schema

    output = io.StringIO(newline="")

    writer = csv.writer(
        output,
        delimiter=",",
        quotechar='"',
        quoting=csv.QUOTE_MINIMAL,
        lineterminator="\n",
    )

    writer.writerow(
        field.name
        for field in schema.fields
    )

    writer.writerows(
        _build_rows(source_id)
    )

    return output.getvalue().encode("utf-8")


def _json_bytes(source_id: str) -> bytes:
    schema = get_source_contract(source_id).physical_schema

    document: dict[str, object] = {}

    for index, field in enumerate(schema.fields):
        if field.enum_values:
            document[field.name] = field.enum_values[0]

        elif field.physical_type == "JSON_BOOLEAN":
            document[field.name] = True

        elif field.physical_type == "JSON_OBJECT":
            document[field.name] = {}

        elif field.physical_type == "JSON_STRING":
            document[field.name] = "fixture"

        elif field.physical_type == "JSON_NUMBER":
            document[field.name] = 0

        else:
            document[field.name] = _scalar(field, index)

    return (
        json.dumps(
            document,
            ensure_ascii=False,
            allow_nan=False,
            separators=(",", ":"),
            sort_keys=True,
        )
        + "\n"
    ).encode("utf-8")


def build_minimal_valid_bytes(source_id: str) -> bytes:
    schema = get_source_contract(source_id).physical_schema

    if schema.format == "CSV":
        return _csv_bytes(source_id)

    if schema.format == "JSON":
        return _json_bytes(source_id)

    raise ValueError(
        f"unsupported format {schema.format}"
    )
