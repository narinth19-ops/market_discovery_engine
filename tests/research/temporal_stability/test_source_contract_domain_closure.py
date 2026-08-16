from __future__ import annotations

from dataclasses import replace

import pytest

from src.research.temporal_stability.source_contract_domain import (
    DatasetContract,
    FieldContract,
    ManifestRole,
    PhysicalSchemaContract,
    SerializationContract,
)
from src.research.temporal_stability.source_contract_registry import (
    SOURCE_CONTRACTS,
)


def _field(**changes: object) -> FieldContract:
    values: dict[str, object] = {
        "ordinal": 1,
        "name": "field",
        "physical_type": "TEXT",
        "scalar_domain": "UTF8Text",
        "lexical_grammar": "strict UTF-8 text",
    }
    values.update(changes)
    return FieldContract(**values)  # type: ignore[arg-type]


def _physical_schema() -> PhysicalSchemaContract:
    schema = next(
        contract.physical_schema
        for contract in SOURCE_CONTRACTS
        if contract.physical_schema is not None
    )
    assert schema is not None
    return schema


def test_field_contract_rejects_boolean_ordinal() -> None:
    with pytest.raises(ValueError):
        _field(ordinal=True)


def test_field_contract_rejects_unknown_finite_policy() -> None:
    with pytest.raises(ValueError):
        _field(finite_policy="UNKNOWN")


def test_field_contract_rejects_enum_domain_without_enum_inventory() -> None:
    with pytest.raises(ValueError):
        _field(
            scalar_domain="Enum",
            lexical_grammar="exact enum token",
        )


def test_field_contract_rejects_enum_inventory_for_non_enum_domain() -> None:
    with pytest.raises(ValueError):
        _field(enum_values=("value",))


def test_dataset_contract_rejects_boolean_expected_cardinality() -> None:
    with pytest.raises(ValueError):
        DatasetContract(
            grain=("field",),
            key=("field",),
            ordering=("field",),
            expected_cardinality=False,
        )


def test_dataset_contract_rejects_unknown_duplicate_policy() -> None:
    with pytest.raises(ValueError):
        DatasetContract(
            grain=("field",),
            key=("field",),
            ordering=("field",),
            duplicate_policy="UNKNOWN",
        )


def test_dataset_contract_rejects_unknown_missing_policy() -> None:
    with pytest.raises(ValueError):
        DatasetContract(
            grain=("field",),
            key=("field",),
            ordering=("field",),
            missing_policy="UNKNOWN",
        )


def test_dataset_contract_rejects_unknown_extra_policy() -> None:
    with pytest.raises(ValueError):
        DatasetContract(
            grain=("field",),
            key=("field",),
            ordering=("field",),
            extra_policy="UNKNOWN",
        )


def test_physical_schema_contract_rejects_unknown_dataset_grain_field() -> None:
    schema = _physical_schema()

    with pytest.raises(ValueError):
        replace(
            schema,
            dataset=replace(schema.dataset, grain=("UNKNOWN",)),
        )


def test_physical_schema_contract_rejects_unknown_dataset_key_field() -> None:
    schema = _physical_schema()

    with pytest.raises(ValueError):
        replace(
            schema,
            dataset=replace(schema.dataset, key=("UNKNOWN",)),
        )


def test_physical_schema_contract_rejects_unknown_dataset_ordering_field() -> None:
    schema = _physical_schema()

    with pytest.raises(ValueError):
        replace(
            schema,
            dataset=replace(schema.dataset, ordering=("UNKNOWN",)),
        )


def test_serialization_contract_rejects_unknown_encoding() -> None:
    with pytest.raises(ValueError):
        SerializationContract(
            encoding="UNKNOWN",
            bom_policy="PROHIBITED",
            newline_policy="LF",
            final_newline=True,
        )


def test_serialization_contract_rejects_unknown_bom_policy() -> None:
    with pytest.raises(ValueError):
        SerializationContract(
            encoding="UTF-8",
            bom_policy="UNKNOWN",
            newline_policy="LF",
            final_newline=True,
        )


def test_serialization_contract_rejects_unknown_newline_policy() -> None:
    with pytest.raises(ValueError):
        SerializationContract(
            encoding="UTF-8",
            bom_policy="PROHIBITED",
            newline_policy="UNKNOWN",
            final_newline=True,
        )


def test_manifest_role_rejects_unknown_package_scope() -> None:
    with pytest.raises(ValueError):
        ManifestRole(
            filename="manifest.json",
            package_scope="UNKNOWN",
        )
