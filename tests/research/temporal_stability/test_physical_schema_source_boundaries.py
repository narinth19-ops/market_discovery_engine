from __future__ import annotations

import json

import pytest

from src.research.temporal_stability.physical_schema_validation import (
    PhysicalSchemaValidationError,
    validate_physical_schema,
)
from src.research.temporal_stability.source_contract_domain import (
    A1FailureCode,
)

from tests.research.temporal_stability.test_physical_schema_validation import (
    _authority,
)

from tests.research.temporal_stability.physical_schema_fixture_factory import (
    build_minimal_valid_bytes,
)


def test_s02_rejects_invalid_enum_value() -> None:
    raw = build_minimal_valid_bytes("S02").decode("utf-8")

    raw = raw.replace(
        ",matched,",
        ",invalid_status,",
        1,
    )

    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(
            _authority("S02", raw.encode("utf-8"))
        )

    assert error.value.failure_code is A1FailureCode.VALUE_FAILURE


def test_s03_rejects_year_outside_contract_range() -> None:
    raw = build_minimal_valid_bytes("S03").decode("utf-8")

    raw = raw.replace(
        ",2016,",
        ",2027,",
        1,
    )

    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(
            _authority("S03", raw.encode("utf-8"))
        )

    assert error.value.failure_code is A1FailureCode.VALUE_FAILURE


def test_s05_rejects_invalid_family_key() -> None:
    raw = build_minimal_valid_bytes("S05").decode("utf-8")

    raw = raw.replace(
        "breakout_strength_bucket",
        "invalid_family",
        1,
    )

    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(
            _authority("S05", raw.encode("utf-8"))
        )

    assert error.value.failure_code is A1FailureCode.VALUE_FAILURE


def test_s07_rejects_invalid_classification() -> None:
    raw = build_minimal_valid_bytes("S07").decode("utf-8")

    raw = raw.replace(
        "insufficient_evidence",
        "invalid_classification",
        1,
    )

    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(
            _authority("S07", raw.encode("utf-8"))
        )

    assert error.value.failure_code is A1FailureCode.VALUE_FAILURE


def test_s12_rejects_invalid_compared_field_name() -> None:
    raw = build_minimal_valid_bytes("S12").decode("utf-8")

    raw = raw.replace(
        ",count,",
        ",invalid_metric,",
        1,
    )

    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(
            _authority("S12", raw.encode("utf-8"))
        )

    assert error.value.failure_code is A1FailureCode.VALUE_FAILURE


def test_s06_rejects_invalid_sha256() -> None:
    raw = build_minimal_valid_bytes("S06").decode("utf-8")

    raw = raw.replace(
        "sha256:",
        "invalid:",
        1,
    )

    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(
            _authority("S06", raw.encode("utf-8"))
        )

    assert error.value.failure_code is A1FailureCode.VALUE_FAILURE


def test_s10_rejects_invalid_depth() -> None:
    raw = build_minimal_valid_bytes("S10").decode("utf-8")

    raw = raw.replace(
        ",1,",
        ",0,",
        1,
    )

    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(
            _authority("S10", raw.encode("utf-8"))
        )

    assert error.value.failure_code is A1FailureCode.VALUE_FAILURE


def test_s13_rejects_noncanonical_json_representation() -> None:
    document = json.loads(
        build_minimal_valid_bytes("S13").decode("utf-8")
    )

    items = list(document.items())
    items.reverse()

    raw = (
        json.dumps(
            dict(items),
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=False,
        )
        + "\n"
    ).encode("utf-8")

    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(
            _authority("S13", raw)
        )

    assert error.value.failure_code is A1FailureCode.SCHEMA_FAILURE


def test_s16_rejects_invalid_selection_rule() -> None:
    raw = build_minimal_valid_bytes("S16").decode("utf-8")

    raw = raw.replace(
        "fewest_predicates_then_lexicographic",
        "invalid_rule",
        1,
    )

    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(
            _authority("S16", raw.encode("utf-8"))
        )

    assert error.value.failure_code is A1FailureCode.VALUE_FAILURE


def test_s01_requires_valid_physical_schema_bytes() -> None:
    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(
            _authority("S01", b"invalid")
        )

    assert error.value.failure_code is A1FailureCode.ENCODING_FAILURE
