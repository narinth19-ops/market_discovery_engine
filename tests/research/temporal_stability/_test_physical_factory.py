from __future__ import annotations

import hashlib
from pathlib import Path

from src.research.temporal_stability.physical_schema_validation import (
    ValidatedPhysicalDataset,
    validate_physical_schema,
)
from src.research.temporal_stability.source_authority import (
    ValidatedAuthorityResult,
    _SOURCE_AUTHORITY_TOKEN,
)
from src.research.temporal_stability.source_contract_registry import (
    get_source_contract,
)


def _canonical_payload(source_id: str) -> bytes:
    contract = get_source_contract(source_id)

    if contract.physical_schema is None:
        raise AssertionError("test source must have physical schema")

    header = ",".join(
        field.name
        for field in contract.physical_schema.fields
    )
    rows = []

    expected = contract.physical_schema.dataset.expected_cardinality

    for i in range(expected):
        row_values = []

        for field in contract.physical_schema.fields:
            if field.name in contract.physical_schema.dataset.key:
                row_values.append(
                    f"candidate-{i+1:04d}"
                )
            elif field.physical_type == "INTEGER":
                row_values.append("1")
            elif field.physical_type == "FLOAT":
                row_values.append("1.0")
            elif field.scalar_domain == "Boolean":
                row_values.append("True")
            elif field.enum_values:
                row_values.append(field.enum_values[0])
            elif field.nullable:
                row_values.append("")
            else:
                row_values.append("candidate-a")

        rows.append(",".join(row_values))

    return (
        header
        + "\n"
        + "\n".join(rows)
        + "\n"
    ).encode("utf-8")


def make_validated_physical_dataset(
    **kwargs: object,
) -> ValidatedPhysicalDataset:
    source_id = kwargs["source_id"]
    assert isinstance(source_id, str)

    raw_bytes = _canonical_payload(source_id)

    authority = ValidatedAuthorityResult(
        source_id=source_id,
        artifact_path=Path("/tmp/test-source.csv").absolute(),
        raw_bytes=raw_bytes,
        sha256=hashlib.sha256(raw_bytes).hexdigest(),
        byte_count=len(raw_bytes),
        authority_type=get_source_contract(source_id)
        .authority
        .authority_type,
        contract_version=get_source_contract(source_id)
        .authority
        .a1_contract_version,
        validation_state="VALIDATED",
        _token=_SOURCE_AUTHORITY_TOKEN,
    )

    return validate_physical_schema(authority)


def forge_validated_physical_dataset(
    dataset: ValidatedPhysicalDataset,
    **changes: object,
) -> ValidatedPhysicalDataset:
    """Simulate corruption after a validated dataset crosses a handoff."""

    forged = object.__new__(ValidatedPhysicalDataset)

    for field_name in (
        "source_id",
        "raw_bytes",
        "sha256",
        "byte_count",
        "authority_type",
        "contract_version",
        "source_schema_version",
        "format",
        "field_names",
        "rows",
    ):
        object.__setattr__(
            forged,
            field_name,
            changes.get(field_name, getattr(dataset, field_name)),
        )

    return forged
