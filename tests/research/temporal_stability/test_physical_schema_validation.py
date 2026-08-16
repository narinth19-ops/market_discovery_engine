from __future__ import annotations

import csv
import hashlib
import io
import inspect
import json
import tempfile
from dataclasses import FrozenInstanceError, replace
from pathlib import Path

import pytest

from src.research.temporal_stability.physical_schema_validation import (
    ImmutableJSONArray,
    ImmutableJSONObject,
    PhysicalSchemaValidationError,
    ValidatedPhysicalDataset,
    validate_physical_schema,
)
from src.research.temporal_stability.artifact_attestation import (
    attest_source_artifact,
)
from src.research.temporal_stability.source_authority import (
    SourceAuthorityRequest,
    SourceAuthorityValidationError,
    ValidatedAuthorityResult,
    validate_source_authority,
)
from src.research.temporal_stability.source_contract_domain import (
    A1FailureCode,
)
from src.research.temporal_stability.source_contract_registry import (
    get_contract_version,
    get_source_contract,
)
from tests.research.temporal_stability.physical_schema_fixture_factory import (
    build_minimal_valid_bytes,
)


_TEST_ARTIFACT_ROOT = Path(
    tempfile.mkdtemp(prefix="physical-authority-")
)


def _authority(
    source_id: str,
    raw_bytes: bytes,
    *,
    sha256: str | None = None,
    authority_type: str | None = None,
    contract_version: int | None = None,
) -> ValidatedAuthorityResult:
    contract = get_source_contract(source_id)
    digest = sha256 or hashlib.sha256(raw_bytes).hexdigest()

    artifact = (
        _TEST_ARTIFACT_ROOT
        / source_id
        / digest
    )
    artifact.parent.mkdir(parents=True, exist_ok=True)
    artifact.write_bytes(raw_bytes)

    if contract.authority.source_schema_version is None:
        result = object.__new__(ValidatedAuthorityResult)
        object.__setattr__(result, "source_id", source_id)
        object.__setattr__(
            result,
            "artifact_path",
            artifact.resolve(strict=True),
        )
        object.__setattr__(result, "raw_bytes", raw_bytes)
        object.__setattr__(result, "sha256", digest)
        object.__setattr__(result, "byte_count", len(raw_bytes))
        object.__setattr__(
            result,
            "authority_type",
            (
                authority_type
                if authority_type is not None
                else contract.authority.authority_type
            ),
        )
        object.__setattr__(
            result,
            "contract_version",
            (
                contract_version
                if contract_version is not None
                else get_contract_version()
            ),
        )
        object.__setattr__(result, "_token", object())
        return result

    return validate_source_authority(
        SourceAuthorityRequest(
            source_id=source_id,
            artifact_path=artifact,
            attestation=attest_source_artifact(
                source_id=source_id,
                artifact_identity="sha256:" + digest,
                expected_sha256=digest,
                authority_type=(
                    authority_type
                    if authority_type is not None
                    else contract.authority.authority_type
                ),
                contract_version=(
                    contract_version
                    if contract_version is not None
                    else get_contract_version()
                ),
                source_schema_version=(
                    contract.authority.source_schema_version
                ),
                issuer_identity="sha256:" + ("0" * 64),
            ),
        )
    )



def _forged_authority(
    source_id: str,
    raw_bytes: bytes,
    *,
    sha256: str,
    authority_type: str | None = None,
) -> ValidatedAuthorityResult:
    contract = get_source_contract(source_id)

    result = object.__new__(ValidatedAuthorityResult)

    object.__setattr__(result, "source_id", source_id)
    object.__setattr__(
        result,
        "artifact_path",
        Path("/frozen/test/forged"),
    )
    object.__setattr__(result, "raw_bytes", raw_bytes)
    object.__setattr__(result, "sha256", sha256)
    object.__setattr__(result, "byte_count", len(raw_bytes))
    object.__setattr__(
        result,
        "authority_type",
        (
            authority_type
            if authority_type is not None
            else contract.authority.authority_type
        ),
    )
    object.__setattr__(
        result,
        "contract_version",
        get_contract_version(),
    )
    object.__setattr__(
        result,
        "_token",
        object(),
    )

    return result


def _valid_s18_bytes() -> bytes:
    return (
        b'{"final_newline":true,"newline":"LF",'
        b'"template_version":"v1","templates":{}}\n'
    )


def _nested_s18_bytes() -> bytes:
    return (
        b'{"final_newline":true,"newline":"LF",'
        b'"template_version":"v1","templates":'
        b'{"alpha":{"items":[{"value":1}]}}}\n'
    )


def _s18_bytes_with_templates(templates: object) -> bytes:
    document = {
        "final_newline": True,
        "newline": "LF",
        "template_version": "v1",
        "templates": templates,
    }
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


def _validated_templates(templates: object) -> object:
    raw_bytes = _s18_bytes_with_templates(templates)
    return validate_physical_schema(_authority("S18", raw_bytes)).rows[0][-1]


def _immutable_json_object_member(value: object, key: str) -> object:
    items = getattr(value, "items", None)
    assert isinstance(items, tuple)
    matches = [item for item in items if item[0] == key]
    assert len(matches) == 1
    return matches[0][1]


def _assert_deeply_immutable(value: object) -> None:
    assert not isinstance(value, (dict, list, set))
    if isinstance(value, ImmutableJSONObject):
        _assert_deeply_immutable(value.items)
    elif isinstance(value, ImmutableJSONArray):
        _assert_deeply_immutable(value.items)
    if isinstance(value, tuple):
        for item in value:
            _assert_deeply_immutable(item)


_S11_HEADER = (
    "edge_identity_hash,child_candidate,child_depth,parent_candidate,"
    "parent_depth,removed_property,removed_property_value,"
    "scheduled_year_count,completed_comparison_count,identical_year_count,"
    "unequal_year_count,all_years_identical,total_differing_positions,"
    "first_unequal_year,evidence_status"
)


def _s11_row(index: int, **replacements: str) -> list[str]:
    values = {
        "edge_identity_hash": f"sha256:{index:064x}",
        "child_candidate": f"atr_regime=high__hour_bucket={index:04d}",
        "child_depth": "2",
        "parent_candidate": "atr_regime=high",
        "parent_depth": "1",
        "removed_property": "hour_bucket",
        "removed_property_value": f"{index:04d}",
        "scheduled_year_count": "11",
        "completed_comparison_count": "11",
        "identical_year_count": "11",
        "unequal_year_count": "0",
        "all_years_identical": "True",
        "total_differing_positions": "0",
        "first_unequal_year": "",
        "evidence_status": "Completed",
    }
    values.update(replacements)
    return [
        values[name]
        for name in _S11_HEADER.split(",")
    ]


def _s11_bytes(
    *,
    rows: list[list[str]] | None = None,
    header: str = _S11_HEADER,
    final_newline: bool = True,
) -> bytes:
    records = rows if rows is not None else [
        _s11_row(index)
        for index in range(203)
    ]
    text = "\n".join(
        [header, *("\x1f".join(row).replace("\x1f", ",") for row in records)]
    )
    if final_newline:
        text += "\n"
    return text.encode("utf-8")


def _s11_bytes_with_first_row(first_row: str) -> bytes:
    rows = [first_row, *(",".join(_s11_row(index)) for index in range(1, 203))]
    return ("\n".join([_S11_HEADER, *rows]) + "\n").encode("utf-8")


def _canonical_s11_bytes(rows: list[list[str]]) -> bytes:
    output = io.StringIO(newline="")
    writer = csv.writer(
        output,
        delimiter=",",
        quotechar='"',
        quoting=csv.QUOTE_MINIMAL,
        lineterminator="\n",
    )
    writer.writerow(_S11_HEADER.split(","))
    writer.writerows(rows)
    return output.getvalue().encode("utf-8")


_S04_HEADER = (
    "candidate,years_tested,total_trades,mean_profit_factor,"
    "median_profit_factor,mean_r,profitable_years,consistency,"
    "robustness_score,sample_size,mean_return,effect_size,"
    "statistical_power,p_value,fdr_rank,fdr_threshold,"
    "adjusted_p_value,is_significant"
)


def _s04_bytes(
    *,
    first_row_replacements: dict[str, str] | None = None,
) -> bytes:
    names = _S04_HEADER.split(",")
    rows: list[str] = []
    for index in range(1125):
        values = {
            "candidate": f"atr_regime=high__hour_bucket={index:04d}",
            "years_tested": "10",
            "total_trades": "100",
            "mean_profit_factor": "1.1",
            "median_profit_factor": "1.1",
            "mean_r": "0.1",
            "profitable_years": "8",
            "consistency": "0.8",
            "robustness_score": "10.0",
            "sample_size": "100",
            "mean_return": "0.1",
            "effect_size": "0.2",
            "statistical_power": "0.8",
            "p_value": "0.01",
            "fdr_rank": str(index + 1),
            "fdr_threshold": "0.01",
            "adjusted_p_value": "0.02",
            "is_significant": "True" if index % 2 == 0 else "False",
        }
        if index == 0 and first_row_replacements:
            values.update(first_row_replacements)
        rows.append(",".join(values[name] for name in names))
    return ("\n".join([_S04_HEADER, *rows]) + "\n").encode("utf-8")


@pytest.mark.parametrize(
    "invalid_input",
    (
        Path("artifact.csv"),
        b"bytes",
        "text",
        {"source_id": "S18"},
        [("field", "value")],
        ("parsed", "row"),
        iter(("arbitrary", "iterable")),
    ),
)
def test_accepts_only_validated_authority_results(invalid_input: object) -> None:
    with pytest.raises(TypeError, match="ValidatedAuthorityResult"):
        validate_physical_schema(invalid_input)  # type: ignore[arg-type]


@pytest.mark.parametrize("source_id", ("S08", "S15", "S21"))
def test_rejects_sources_without_a_physical_schema(source_id: str) -> None:
    with pytest.raises(
        PhysicalSchemaValidationError,
        match="physical schema",
    ):
        validate_physical_schema(_authority(source_id, b"opaque"))


def test_rejects_authority_binding_mismatch() -> None:
    content = _valid_s18_bytes()
    artifact = (
        _TEST_ARTIFACT_ROOT
        / "authority-mismatch"
    )
    artifact.parent.mkdir(parents=True, exist_ok=True)
    artifact.write_bytes(content)

    contract = get_source_contract("S18")

    with pytest.raises(
        SourceAuthorityValidationError,
        match="authority type mismatch",
    ):
        validate_source_authority(
            SourceAuthorityRequest(
                source_id="S18",
                artifact_path=artifact,
                attestation=attest_source_artifact(
                    source_id="S18",
                    artifact_identity=(
                        "sha256:"
                        + hashlib.sha256(content).hexdigest()
                    ),
                    expected_sha256=hashlib.sha256(
                        content
                    ).hexdigest(),
                    authority_type="wrong_authority",
                    contract_version=get_contract_version(),
                    source_schema_version=(
                        contract.authority.source_schema_version
                    ),
                    issuer_identity=(
                        "sha256:"
                        + ("0" * 64)
                    ),
                ),
            )
        )


def test_propagates_digest_mismatch_as_authority_failure() -> None:
    with pytest.raises(
        PhysicalSchemaValidationError,
        match="digest",
    ) as error:
        validate_physical_schema(
            _forged_authority(
                    "S18",
                    _valid_s18_bytes(),
                    sha256="0" * 64,
                )
        )

    assert error.value.failure_code is A1FailureCode.AUTHORITY_FAILURE


@pytest.mark.parametrize(
    "raw_bytes",
    (
        b"\xff\xfeinvalid utf-8",
        b"\xef\xbb\xbf" + _valid_s18_bytes(),
        _valid_s18_bytes().replace(b"\n", b"\r\n"),
        _valid_s18_bytes().rstrip(b"\n"),
    ),
)
def test_rejects_encoding_bom_and_newline_contract_failures(
    raw_bytes: bytes,
) -> None:
    with pytest.raises(
        PhysicalSchemaValidationError,
    ) as error:
        validate_physical_schema(_authority("S18", raw_bytes))

    assert error.value.failure_code is A1FailureCode.ENCODING_FAILURE


@pytest.mark.parametrize(
    "header",
    (
        _S11_HEADER.replace(",evidence_status", ""),
        _S11_HEADER + ",unexpected",
        ",".join(reversed(_S11_HEADER.split(","))),
    ),
)
def test_rejects_missing_extra_and_reordered_csv_headers(header: str) -> None:
    with pytest.raises(
        PhysicalSchemaValidationError,
        match="header",
    ) as error:
        validate_physical_schema(_authority("S11", _s11_bytes(header=header)))

    assert error.value.failure_code is A1FailureCode.SCHEMA_FAILURE


def test_rejects_malformed_csv_quoting() -> None:
    raw_bytes = (_S11_HEADER + '\n"unterminated\n').encode("utf-8")

    with pytest.raises(
        PhysicalSchemaValidationError,
        match="CSV",
    ) as error:
        validate_physical_schema(_authority("S11", raw_bytes))

    assert error.value.failure_code is A1FailureCode.SCHEMA_FAILURE


@pytest.mark.parametrize(
    "raw_bytes",
    (
        b'{"final_newline":true,"newline":"LF",'
        b'"template_version":"v1","template_version":"v2",'
        b'"templates":{}}\n',
        b'{"final_newline":true,"newline":"LF","templates":{}}\n',
        b'{"extra":0,"final_newline":true,"newline":"LF",'
        b'"template_version":"v1","templates":{}}\n',
        b'{"newline":"LF","final_newline":true,'
        b'"template_version":"v1","templates":{}}\n',
    ),
)
def test_rejects_duplicate_missing_extra_or_reordered_json_properties(
    raw_bytes: bytes,
) -> None:
    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(_authority("S18", raw_bytes))

    assert error.value.failure_code is A1FailureCode.SCHEMA_FAILURE


def test_rejects_noncanonical_lexical_forms() -> None:
    rows = [_s11_row(index) for index in range(203)]
    rows[0] = _s11_row(0, child_depth="02")

    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(_authority("S11", _s11_bytes(rows=rows)))

    assert error.value.failure_code is A1FailureCode.VALUE_FAILURE


def test_enforces_nullability() -> None:
    raw_bytes = _valid_s18_bytes().replace(
        b'"template_version":"v1"',
        b'"template_version":null',
    )

    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(_authority("S18", raw_bytes))

    assert error.value.failure_code is A1FailureCode.VALUE_FAILURE


@pytest.mark.parametrize("token", ("NaN", "Infinity", "-Infinity"))
def test_rejects_nonfinite_values_for_finite_only_fields(token: str) -> None:
    raw_bytes = _s04_bytes(first_row_replacements={"mean_return": token})

    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(_authority("S04", raw_bytes))

    assert error.value.failure_code is A1FailureCode.VALUE_FAILURE


def test_rejects_values_outside_enum_domains() -> None:
    rows = [_s11_row(index) for index in range(203)]
    rows[0] = _s11_row(0, evidence_status="WarningOnly")

    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(_authority("S11", _s11_bytes(rows=rows)))

    assert error.value.failure_code is A1FailureCode.VALUE_FAILURE


def test_rejects_values_outside_numeric_ranges() -> None:
    rows = [_s11_row(index) for index in range(203)]
    rows[0] = _s11_row(0, completed_comparison_count="-1")

    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(_authority("S11", _s11_bytes(rows=rows)))

    assert error.value.failure_code is A1FailureCode.VALUE_FAILURE


def test_rejects_duplicate_identical_physical_keys() -> None:
    rows = [_s11_row(index) for index in range(203)]
    rows[-1] = rows[0].copy()

    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(_authority("S11", _s11_bytes(rows=rows)))

    assert error.value.failure_code is A1FailureCode.CONFLICT_FAILURE


def test_rejects_duplicate_conflicting_physical_keys() -> None:
    rows = [_s11_row(index) for index in range(203)]
    rows[-1] = _s11_row(
        0,
        completed_comparison_count="10",
        identical_year_count="10",
        unequal_year_count="1",
        all_years_identical="False",
        total_differing_positions="1",
        first_unequal_year="2016",
    )

    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(_authority("S11", _s11_bytes(rows=rows)))

    assert error.value.failure_code is A1FailureCode.CONFLICT_FAILURE


def test_rejects_incorrect_physical_cardinality() -> None:
    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(
            _authority("S11", _s11_bytes(rows=[_s11_row(0)]))
        )

    assert error.value.failure_code is A1FailureCode.CARDINALITY_FAILURE



def test_rejects_s02_invalid_membership_enum() -> None:
    raw_bytes = build_minimal_valid_bytes("S02")
    text = raw_bytes.decode("utf-8")
    text = text.replace(
        "matched",
        "invalid_status",
        1,
    )

    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(
            _authority("S02", text.encode("utf-8"))
        )

    assert error.value.failure_code is A1FailureCode.VALUE_FAILURE


def test_rejects_s03_test_year_outside_contract_range() -> None:
    raw_bytes = build_minimal_valid_bytes("S03")
    text = raw_bytes.decode("utf-8")
    lines = text.splitlines()

    header = lines[0].split(",")
    year_index = header.index("test_year")

    values = lines[1].split(",")
    values[year_index] = "2030"
    lines[1] = ",".join(values)

    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(
            _authority("S03", ("\n".join(lines) + "\n").encode("utf-8"))
        )

    assert error.value.failure_code is A1FailureCode.VALUE_FAILURE


def test_rejects_s04_zero_years_tested() -> None:
    raw_bytes = build_minimal_valid_bytes("S04")
    text = raw_bytes.decode("utf-8")
    lines = text.splitlines()

    header = lines[0].split(",")
    index = header.index("years_tested")

    values = lines[1].split(",")
    values[index] = "0"
    lines[1] = ",".join(values)

    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(
            _authority("S04", ("\n".join(lines) + "\n").encode("utf-8"))
        )

    assert error.value.failure_code is A1FailureCode.VALUE_FAILURE


def test_rejects_s06_invalid_physical_ordering() -> None:
    raw_bytes = build_minimal_valid_bytes("S06")
    lines = raw_bytes.decode("utf-8").splitlines()

    header = lines[0]
    first = lines[1]
    second = lines[2]

    lines[1] = second
    lines[2] = first

    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(
            _authority("S06", ("\n".join(lines) + "\n").encode("utf-8"))
        )

    assert error.value.failure_code is A1FailureCode.SCHEMA_FAILURE


def test_rejects_s05_invalid_family_key_enum() -> None:
    raw_bytes = build_minimal_valid_bytes("S05")
    text = raw_bytes.decode("utf-8")
    lines = text.splitlines()

    header = lines[0].split(",")
    index = header.index("family_key")

    values = lines[1].split(",")
    values[index] = "invalid_family"
    lines[1] = ",".join(values)

    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(
            _authority("S05", ("\n".join(lines) + "\n").encode("utf-8"))
        )

    assert error.value.failure_code is A1FailureCode.VALUE_FAILURE


def test_rejects_s05_invalid_family_ordering() -> None:
    raw_bytes = build_minimal_valid_bytes("S05")
    lines = raw_bytes.decode("utf-8").splitlines()

    lines[1], lines[2] = lines[2], lines[1]

    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(
            _authority("S05", ("\n".join(lines) + "\n").encode("utf-8"))
        )

    assert error.value.failure_code is A1FailureCode.SCHEMA_FAILURE


def test_rejects_s12_invalid_compared_field_ordinal() -> None:
    raw_bytes = build_minimal_valid_bytes("S12")
    text = raw_bytes.decode("utf-8")
    lines = text.splitlines()

    header = lines[0].split(",")
    index = header.index("compared_field_ordinal")

    values = lines[1].split(",")
    values[index] = "0"
    lines[1] = ",".join(values)

    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(
            _authority("S12", ("\n".join(lines) + "\n").encode("utf-8"))
        )

    assert error.value.failure_code is A1FailureCode.VALUE_FAILURE


def test_rejects_s12_duplicate_physical_keys() -> None:
    raw_bytes = build_minimal_valid_bytes("S12")
    lines = raw_bytes.decode("utf-8").splitlines()

    lines[-1] = lines[1]

    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(
            _authority("S12", ("\n".join(lines) + "\n").encode("utf-8"))
        )

    assert error.value.failure_code is A1FailureCode.CONFLICT_FAILURE



def test_rejects_s10_child_depth_outside_contract_range() -> None:
    raw_bytes = build_minimal_valid_bytes("S10")
    text = raw_bytes.decode("utf-8")
    lines = text.splitlines()

    header = lines[0].split(",")
    index = header.index("child_depth")

    values = lines[1].split(",")
    values[index] = "0"
    lines[1] = ",".join(values)

    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(
            _authority("S10", ("\n".join(lines) + "\n").encode("utf-8"))
        )

    assert error.value.failure_code is A1FailureCode.VALUE_FAILURE


def test_rejects_s13_missing_json_property() -> None:
    raw_bytes = build_minimal_valid_bytes("S13")
    document = json.loads(raw_bytes.decode("utf-8"))

    del document["annual_validity_contract"]

    invalid_bytes = (
        json.dumps(
            document,
            ensure_ascii=False,
            allow_nan=False,
            separators=(",", ":"),
            sort_keys=True,
        )
        + "\n"
    ).encode("utf-8")

    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(
            _authority("S13", invalid_bytes)
        )

    assert error.value.failure_code is A1FailureCode.SCHEMA_FAILURE


def test_rejects_s16_invalid_selection_rule_enum() -> None:
    raw_bytes = build_minimal_valid_bytes("S16")
    text = raw_bytes.decode("utf-8")

    text = text.replace(
        "fewest_predicates_then_lexicographic",
        "invalid_selection_rule",
        1,
    )

    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(
            _authority("S16", text.encode("utf-8"))
        )

    assert error.value.failure_code is A1FailureCode.VALUE_FAILURE



def test_validates_s01_physical_schema_contract() -> None:
    raw_bytes = build_minimal_valid_bytes("S01")

    result = validate_physical_schema(
        _authority("S01", raw_bytes)
    )

    assert isinstance(result, ValidatedPhysicalDataset)
    assert result.source_id == "S01"
    assert isinstance(result.rows, tuple)
    assert len(result.rows) == 4114
    assert result.rows[0][0] == "candidate_000000"


def test_validates_s02_physical_schema_contract() -> None:
    raw_bytes = build_minimal_valid_bytes("S02")

    result = validate_physical_schema(
        _authority("S02", raw_bytes)
    )

    assert isinstance(result, ValidatedPhysicalDataset)
    assert result.source_id == "S02"
    assert isinstance(result.rows, tuple)
    assert len(result.rows) == 6130
    assert result.rows[0][0] == "lineage_id_000000"
    assert result.rows[0][3] == "matched"


def test_validates_s03_physical_schema_contract() -> None:
    raw_bytes = build_minimal_valid_bytes("S03")

    result = validate_physical_schema(
        _authority("S03", raw_bytes)
    )

    assert isinstance(result, ValidatedPhysicalDataset)
    assert result.source_id == "S03"
    assert isinstance(result.rows, tuple)
    assert len(result.rows) == 12375
    assert result.rows[0][-1] == "candidate_000000"


def test_validates_s04_physical_schema_contract() -> None:
    raw_bytes = build_minimal_valid_bytes("S04")

    result = validate_physical_schema(
        _authority("S04", raw_bytes)
    )

    assert isinstance(result, ValidatedPhysicalDataset)
    assert result.source_id == "S04"
    assert isinstance(result.rows, tuple)
    assert len(result.rows) == 1125
    assert result.rows[0][0] == "candidate_000000"
    assert result.rows[0][-1] is True



def test_validates_s05_physical_schema_contract() -> None:
    raw_bytes = build_minimal_valid_bytes("S05")

    result = validate_physical_schema(
        _authority("S05", raw_bytes)
    )

    assert isinstance(result, ValidatedPhysicalDataset)
    assert result.source_id == "S05"
    assert isinstance(result.rows, tuple)
    assert len(result.rows) == 1496
    assert result.rows[0][0] == "candidate_000000"
    assert result.rows[0][1] == "breakout_strength_bucket"
    assert result.rows[0][2] == 1



def test_validates_s06_physical_schema_contract() -> None:
    raw_bytes = build_minimal_valid_bytes("S06")

    result = validate_physical_schema(
        _authority("S06", raw_bytes)
    )

    assert isinstance(result, ValidatedPhysicalDataset)
    assert result.source_id == "S06"
    assert isinstance(result.rows, tuple)
    assert len(result.rows) == 1953
    assert result.rows[0][0].startswith("sha256:")
    assert result.rows[0][1] == "candidate_001627"
    assert result.rows[0][2] == 1627



def test_validates_s07_physical_schema_contract() -> None:
    raw_bytes = build_minimal_valid_bytes("S07")

    result = validate_physical_schema(
        _authority("S07", raw_bytes)
    )

    assert isinstance(result, ValidatedPhysicalDataset)
    assert result.source_id == "S07"
    assert isinstance(result.rows, tuple)
    assert len(result.rows) == 374
    assert result.rows[0][0] == "candidate_000000"
    assert result.rows[0][-1] in {
        "insufficient_evidence",
        "temporally_persistent",
        "temporally_unstable",
        "indeterminate",
    }


def test_validates_s10_physical_schema_contract() -> None:
    raw_bytes = build_minimal_valid_bytes("S10")

    result = validate_physical_schema(
        _authority("S10", raw_bytes)
    )

    assert isinstance(result, ValidatedPhysicalDataset)
    assert result.source_id == "S10"
    assert isinstance(result.rows, tuple)
    assert len(result.rows) == 4500
    assert result.rows[0][0] == "child_candidate_000000"
    assert result.rows[0][6].startswith("sha256:")
    assert result.rows[0][8] == 1



def test_validates_s11_physical_schema_contract() -> None:
    raw_bytes = build_minimal_valid_bytes("S11")

    result = validate_physical_schema(
        _authority("S11", raw_bytes)
    )

    assert isinstance(result, ValidatedPhysicalDataset)
    assert result.source_id == "S11"
    assert isinstance(result.rows, tuple)
    assert len(result.rows) == 203
    assert result.rows[0][0].startswith("sha256:")
    assert result.rows[0][-1] == "Completed"



def test_validates_s12_physical_schema_contract() -> None:
    raw_bytes = build_minimal_valid_bytes("S12")

    result = validate_physical_schema(
        _authority("S12", raw_bytes)
    )

    assert isinstance(result, ValidatedPhysicalDataset)
    assert result.source_id == "S12"
    assert isinstance(result.rows, tuple)
    assert len(result.rows) == 15631
    assert result.rows[0][0].startswith("sha256:")
    assert result.rows[0][1] == "candidate_a_000000"
    assert result.rows[0][3] == 2016
    assert result.rows[0][10] is True



def test_validates_s16_physical_schema_contract() -> None:
    raw_bytes = build_minimal_valid_bytes("S16")

    result = validate_physical_schema(
        _authority("S16", raw_bytes)
    )

    assert isinstance(result, ValidatedPhysicalDataset)
    assert result.source_id == "S16"
    assert isinstance(result.rows, tuple)
    assert len(result.rows) == 1750
    assert result.rows[0][0].startswith("sha256:")
    assert result.rows[0][1].startswith("sha256:")
    assert result.rows[0][3] == "fixture_001627"
    assert result.rows[0][5] == "fewest_predicates_then_lexicographic"



def test_validates_s13_physical_schema_contract() -> None:
    raw_bytes = build_minimal_valid_bytes("S13")

    result = validate_physical_schema(
        _authority("S13", raw_bytes)
    )

    assert isinstance(result, ValidatedPhysicalDataset)
    assert result.source_id == "S13"
    assert isinstance(result.rows, tuple)
    assert len(result.rows) == 1
    assert len(result.field_names) == 37
    assert result.rows[0][0] == "fixture_000000"
    assert result.rows[0][36] == "fixture_000036"



def test_validates_s18_physical_schema_contract() -> None:
    raw_bytes = build_minimal_valid_bytes("S18")

    result = validate_physical_schema(
        _authority("S18", raw_bytes)
    )

    assert isinstance(result, ValidatedPhysicalDataset)
    assert result.source_id == "S18"
    assert isinstance(result.rows, tuple)
    assert len(result.rows) == 1
    assert len(result.field_names) == 4
    assert result.rows[0][0] is True
    assert result.rows[0][1] == "LF"
    assert result.rows[0][2] == "fixture"



def test_preserves_declared_row_order_in_immutable_typed_output() -> None:
    raw_bytes = _s11_bytes()

    result = validate_physical_schema(_authority("S11", raw_bytes))

    assert isinstance(result, ValidatedPhysicalDataset)
    assert isinstance(result.rows, tuple)
    assert len(result.rows) == 203
    assert result.rows[0][0] == "sha256:" + "0" * 64
    assert result.rows[-1][0] == f"sha256:{202:064x}"

    with pytest.raises(FrozenInstanceError):
        result.source_id = "S18"  # type: ignore[misc]


def test_preserves_raw_bytes_digest_and_source_identity_exactly() -> None:
    raw_bytes = _valid_s18_bytes()
    authority = _authority("S18", raw_bytes)

    result = validate_physical_schema(authority)

    assert result.source_id == authority.source_id
    assert result.raw_bytes is authority.raw_bytes
    assert result.raw_bytes == raw_bytes
    assert result.sha256 == authority.sha256
    assert result.authority_type == authority.authority_type
    assert result.contract_version == authority.contract_version


def test_validation_does_not_filter_the_physical_candidate_cohort() -> None:
    raw_bytes = _s04_bytes()

    result = validate_physical_schema(_authority("S04", raw_bytes))

    assert len(result.rows) == 1125
    assert sum(row[-1] is True for row in result.rows) == 563
    assert sum(row[-1] is False for row in result.rows) == 562


def test_json_object_output_is_immutable_at_the_top_level() -> None:
    result = validate_physical_schema(_authority("S18", _nested_s18_bytes()))

    templates = result.rows[0][-1]
    assert isinstance(templates, ImmutableJSONObject)
    assert type(templates.items) is tuple
    assert tuple(key for key, _ in templates.items) == ("alpha",)
    _assert_deeply_immutable(templates)
    with pytest.raises(FrozenInstanceError):
        templates.items = ()  # type: ignore[misc]
    with pytest.raises(TypeError):
        templates.items[0] = ("replacement", None)  # type: ignore[index]


def test_nested_json_objects_are_immutable() -> None:
    result = validate_physical_schema(_authority("S18", _nested_s18_bytes()))

    templates = result.rows[0][-1]
    assert isinstance(templates, ImmutableJSONObject)
    nested_object = _immutable_json_object_member(templates, "alpha")
    assert isinstance(nested_object, ImmutableJSONObject)
    assert type(nested_object.items) is tuple
    _assert_deeply_immutable(nested_object)
    with pytest.raises(FrozenInstanceError):
        nested_object.items = ()  # type: ignore[misc]
    with pytest.raises(TypeError):
        nested_object.items[0] = ("replacement", None)  # type: ignore[index]


def test_nested_json_arrays_are_immutable() -> None:
    result = validate_physical_schema(_authority("S18", _nested_s18_bytes()))

    templates = result.rows[0][-1]
    assert isinstance(templates, ImmutableJSONObject)
    nested_object = _immutable_json_object_member(templates, "alpha")
    assert isinstance(nested_object, ImmutableJSONObject)
    nested_array = _immutable_json_object_member(nested_object, "items")
    assert isinstance(nested_array, ImmutableJSONArray)
    assert type(nested_array.items) is tuple
    assert isinstance(nested_array.items[0], ImmutableJSONObject)
    _assert_deeply_immutable(nested_array)
    with pytest.raises(FrozenInstanceError):
        nested_array.items = ()  # type: ignore[misc]
    with pytest.raises(TypeError):
        nested_array.items[0] = None  # type: ignore[index]


def test_validated_output_contains_no_reachable_mutable_json_container() -> None:
    result = validate_physical_schema(_authority("S18", _nested_s18_bytes()))

    _assert_deeply_immutable(result.rows)


def test_repeated_json_validation_returns_equal_immutable_values() -> None:
    raw_bytes = _nested_s18_bytes()

    first = validate_physical_schema(_authority("S18", raw_bytes))
    second = validate_physical_schema(_authority("S18", raw_bytes))

    assert first.rows == second.rows
    _assert_deeply_immutable(first.rows)
    _assert_deeply_immutable(second.rows)


def test_immutable_json_preserves_empty_object_vs_empty_array_kind() -> None:
    object_value = _validated_templates({"value": {}})
    array_value = _validated_templates({"value": []})

    assert object_value != array_value
    nested_object = _immutable_json_object_member(object_value, "value")
    nested_array = _immutable_json_object_member(array_value, "value")
    assert type(nested_object) is not type(nested_array)


def test_immutable_json_preserves_object_vs_pair_shaped_array_kind() -> None:
    object_value = _validated_templates({"value": {"alpha": 1}})
    array_value = _validated_templates({"value": [["alpha", 1]]})

    assert object_value != array_value
    nested_object = _immutable_json_object_member(object_value, "value")
    nested_array = _immutable_json_object_member(array_value, "value")
    assert type(nested_object) is not type(nested_array)


def test_immutable_json_preserves_nested_container_kinds() -> None:
    object_value = _validated_templates(
        {"outer": {"inner": {"leaf": []}}}
    )
    array_value = _validated_templates(
        {"outer": {"inner": {"leaf": {}}}}
    )

    assert object_value != array_value
    outer = _immutable_json_object_member(object_value, "outer")
    inner = _immutable_json_object_member(outer, "inner")
    leaf_array = _immutable_json_object_member(inner, "leaf")
    other_outer = _immutable_json_object_member(array_value, "outer")
    other_inner = _immutable_json_object_member(other_outer, "inner")
    leaf_object = _immutable_json_object_member(other_inner, "leaf")
    assert type(leaf_array) is not type(leaf_object)


def test_immutable_json_preserves_deeply_nested_container_kinds() -> None:
    object_value = _validated_templates(
        {"level_1": [{"level_2": [{"level_3": {}}]}]}
    )
    array_value = _validated_templates(
        {"level_1": [{"level_2": [{"level_3": []}]}]}
    )

    assert object_value != array_value


def test_immutable_json_uses_explicit_deeply_immutable_container_types() -> None:
    value = _validated_templates(
        {"object": {"nested": []}, "array": [{"nested": {}}]}
    )

    assert not isinstance(value, tuple)
    _assert_deeply_immutable(value)
    nested_object = _immutable_json_object_member(value, "object")
    nested_array = _immutable_json_object_member(value, "array")
    assert not isinstance(nested_object, (dict, list, set, tuple))
    assert not isinstance(nested_array, (dict, list, set, tuple))


def test_repeated_json_validation_is_equal_without_erasing_container_kind() -> None:
    object_bytes = _s18_bytes_with_templates({"value": {}})
    array_bytes = _s18_bytes_with_templates({"value": []})

    first_object = validate_physical_schema(_authority("S18", object_bytes))
    second_object = validate_physical_schema(_authority("S18", object_bytes))
    first_array = validate_physical_schema(_authority("S18", array_bytes))
    second_array = validate_physical_schema(_authority("S18", array_bytes))

    assert first_object.rows == second_object.rows
    assert first_array.rows == second_array.rows
    assert first_object.rows != first_array.rows


def test_immutable_json_object_key_order_is_deterministic() -> None:
    value = _validated_templates({"alpha": 1, "beta": 2, "gamma": 3})

    items = getattr(value, "items", None)
    assert isinstance(items, tuple)
    assert tuple(key for key, _ in items) == ("alpha", "beta", "gamma")


@pytest.mark.parametrize(
    "items",
    [
        pytest.param([], id="list-storage"),
        pytest.param({}, id="dictionary-storage"),
        pytest.param(([],), id="mutable-nested-list"),
        pytest.param(({},), id="mutable-nested-dictionary"),
        pytest.param((set(),), id="mutable-nested-set"),
        pytest.param((float("nan"),), id="nan"),
        pytest.param((float("inf"),), id="positive-infinity"),
        pytest.param((float("-inf"),), id="negative-infinity"),
    ],
)
def test_immutable_json_array_rejects_invalid_items(items: object) -> None:
    with pytest.raises((TypeError, ValueError)):
        ImmutableJSONArray(items)  # type: ignore[arg-type]


def test_immutable_json_array_accepts_supported_immutable_items() -> None:
    nested_object = ImmutableJSONObject((("value", 1),))
    nested_array = ImmutableJSONArray((None, True, 1, 1.5, "text"))

    assert ImmutableJSONArray(()).items == ()
    assert ImmutableJSONArray((nested_object, nested_array)).items == (
        nested_object,
        nested_array,
    )


@pytest.mark.parametrize(
    "items",
    [
        pytest.param([], id="list-storage"),
        pytest.param(("not-an-entry",), id="entry-not-tuple"),
        pytest.param((("key",),), id="entry-too-short"),
        pytest.param((("key", 1, 2),), id="entry-too-long"),
        pytest.param(((1, "value"),), id="non-string-key"),
        pytest.param((("key", []),), id="mutable-nested-list"),
        pytest.param((("key", {}),), id="mutable-nested-dictionary"),
        pytest.param((("key", float("nan")),), id="nonfinite-value"),
    ],
)
def test_immutable_json_object_rejects_invalid_entries(items: object) -> None:
    with pytest.raises((TypeError, ValueError)):
        ImmutableJSONObject(items)  # type: ignore[arg-type]


def test_immutable_json_object_rejects_duplicate_keys() -> None:
    with pytest.raises(ValueError, match="unique"):
        ImmutableJSONObject((("key", 1), ("key", 2)))


def test_immutable_json_object_accepts_ordered_supported_items() -> None:
    nested_array = ImmutableJSONArray((1, 2))
    nested_object = ImmutableJSONObject((("nested", None),))
    value = ImmutableJSONObject(
        (("beta", nested_array), ("alpha", nested_object))
    )

    assert ImmutableJSONObject(()).items == ()
    assert value.items == (
        ("beta", nested_array),
        ("alpha", nested_object),
    )


def test_registry_ordering_metadata_controls_validation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import src.research.temporal_stability.physical_schema_validation as module

    authority = _authority("S11", _s11_bytes(
        rows=[
            _s11_row(0, child_candidate="z_candidate"),
            _s11_row(1, child_candidate="a_candidate"),
            *[_s11_row(index) for index in range(2, 203)],
        ]
    ))
    contract = get_source_contract("S11")
    assert contract.physical_schema is not None
    dataset = replace(
        contract.physical_schema.dataset,
        ordering=("child_candidate ascending",),
    )
    replacement = replace(
        contract,
        physical_schema=replace(contract.physical_schema, dataset=dataset),
    )
    monkeypatch.setattr(
        module,
        "get_source_contract",
        lambda source_id: (
            replacement
            if source_id == "S11"
            else get_source_contract(source_id)
        ),
    )

    with pytest.raises(PhysicalSchemaValidationError, match="ordering"):
        module.validate_physical_schema(authority)


def test_non_scientific_source_order_is_not_silently_replaced(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import src.research.temporal_stability.physical_schema_validation as module

    rows = [_s11_row(index) for index in range(203)]
    rows[0], rows[1] = rows[1], rows[0]
    authority = _authority("S11", _s11_bytes(rows=rows))
    contract = get_source_contract("S11")
    assert contract.physical_schema is not None
    dataset = replace(
        contract.physical_schema.dataset,
        ordering=("source row order; non-scientific",),
    )
    replacement = replace(
        contract,
        physical_schema=replace(contract.physical_schema, dataset=dataset),
    )
    monkeypatch.setattr(
        module,
        "get_source_contract",
        lambda source_id: (
            replacement
            if source_id == "S11"
            else get_source_contract(source_id)
        ),
    )

    result = module.validate_physical_schema(authority)

    assert result.rows[0][0] == f"sha256:{1:064x}"
    assert result.rows[1][0] == f"sha256:{0:064x}"


def test_validator_contains_no_source_specific_ordering_authority() -> None:
    import src.research.temporal_stability.physical_schema_validation as module

    source = inspect.getsource(module._validate_order)

    assert "order_fields" not in source
    assert all(f'"S{ordinal:02d}"' not in source for ordinal in range(1, 22))


def test_rejects_unnecessarily_quoted_integer() -> None:
    row = _s11_row(0)
    row[2] = '"2"'

    with pytest.raises(PhysicalSchemaValidationError, match="canonical"):
        validate_physical_schema(
            _authority("S11", _s11_bytes_with_first_row(",".join(row)))
        )


def test_rejects_unnecessarily_quoted_plain_string() -> None:
    row = _s11_row(0)
    row[5] = '"hour_bucket"'

    with pytest.raises(PhysicalSchemaValidationError, match="canonical"):
        validate_physical_schema(
            _authority("S11", _s11_bytes_with_first_row(",".join(row)))
        )


def test_accepts_canonically_required_csv_quoting() -> None:
    rows = [_s11_row(index) for index in range(203)]
    rows[0][6] = "hour,bucket"
    raw_bytes = _canonical_s11_bytes(rows)

    result = validate_physical_schema(_authority("S11", raw_bytes))

    assert result.rows[0][6] == "hour,bucket"
    assert result.raw_bytes == raw_bytes


def test_equivalent_decoded_csv_values_require_canonical_bytes() -> None:
    canonical_row = _s11_row(0)
    noncanonical_row = canonical_row.copy()
    noncanonical_row[2] = '"2"'
    canonical = _s11_bytes_with_first_row(",".join(canonical_row))
    noncanonical = _s11_bytes_with_first_row(",".join(noncanonical_row))

    canonical_result = validate_physical_schema(_authority("S11", canonical))
    with pytest.raises(PhysicalSchemaValidationError, match="canonical"):
        validate_physical_schema(_authority("S11", noncanonical))

    assert canonical_result.rows[0][2] == 2


def test_canonical_csv_reserialization_matches_original_bytes() -> None:
    rows = [_s11_row(index) for index in range(203)]
    rows[0][6] = "hour,bucket"
    raw_bytes = _canonical_s11_bytes(rows)

    result = validate_physical_schema(_authority("S11", raw_bytes))

    assert result.raw_bytes == _canonical_s11_bytes(rows)


def test_canonical_csv_quoting_and_final_newline_are_jointly_required() -> None:
    rows = [_s11_row(index) for index in range(203)]
    rows[0][6] = "hour,bucket"
    canonical = _canonical_s11_bytes(rows)

    validate_physical_schema(_authority("S11", canonical))
    with pytest.raises(PhysicalSchemaValidationError) as error:
        validate_physical_schema(_authority("S11", canonical.rstrip(b"\n")))

    assert error.value.failure_code is A1FailureCode.ENCODING_FAILURE


def test_module_has_no_publication_a7_or_logical_view_dependency() -> None:
    import src.research.temporal_stability.physical_schema_validation as module

    source = Path(module.__file__).read_text(encoding="utf-8")
    prohibited_dependencies = (
        "src.research.analysis.publication",
        "src.research.temporal_stability.logical",
        "a7",
        "cohort",
        "reconciliation",
        "confirmation",
    )

    assert all(
        dependency not in source.lower()
        for dependency in prohibited_dependencies
    )