from pathlib import Path
import hashlib
import importlib
import inspect
from datetime import datetime, timedelta


MODULE = (
    "src.research.strategy."
    "generation3_m145_production_historical_input_loader"
)

RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)
RESULT_SHA256 = (
    "d9724b6159fbf44870e944390f8e36644e46044bf02ef2037cb697a2c8068fc0"
)


def _result_sha256() -> str:
    return hashlib.sha256(RESULT.read_bytes()).hexdigest()

M144 = (
    "sha256:"
    "fb4228fc019bdd93595ac397803028fa4d453db1736c94cad541610348cd0ba0"
)


def _module():
    return importlib.import_module(MODULE)


def test_loader_module_exists() -> None:
    m = _module()
    assert m is not None


def test_loader_binds_exact_m144_identity() -> None:
    m = _module()

    assert (
        m.GENERATION3_PRODUCTION_RUNTIME_INGRESS_INPUT_IDENTITY_FREEZE_IDENTITY
        == M144
    )


def test_loader_exposes_observation_loader() -> None:
    m = _module()

    assert hasattr(
        m,
        "load_generation3_m145_production_observation_rows",
    )

    assert hasattr(
        m,
        "load_generation3_m145_production_calibration_observation_rows",
    )


def test_loader_exposes_raw_bar_loader() -> None:
    m = _module()

    assert hasattr(
        m,
        "load_generation3_m145_production_canonical_bar_rows",
    )


def test_loaders_accept_no_scientific_overrides() -> None:
    m = _module()

    obs = inspect.signature(
        m.load_generation3_m145_production_observation_rows
    )
    calibration = inspect.signature(
        m.load_generation3_m145_production_calibration_observation_rows
    )
    bars = inspect.signature(
        m.load_generation3_m145_production_canonical_bar_rows
    )

    assert len(obs.parameters) == 0
    assert len(calibration.parameters) == 0
    assert len(bars.parameters) == 0


def test_loader_requires_exact_frozen_input_hashes() -> None:
    m = _module()

    assert m.GENERATION3_EXACT_INPUT_IDENTITY_BINDING_REQUIRED is True
    assert m.GENERATION3_INPUT_MUTATION_ALLOWED is False


def test_loader_preserves_exact_year_roles() -> None:
    m = _module()

    assert m.GENERATION3_OBSERVATION_CALIBRATION_YEAR == 2015
    assert m.GENERATION3_OBSERVATION_RUNTIME_YEARS == tuple(
        range(2016, 2026)
    )
    assert m.GENERATION3_RAW_BAR_RUNTIME_YEARS == tuple(
        range(2016, 2027)
    )

    assert (
        m.GENERATION3_2026_RAW_BAR_ROLE
        == "LATE_2025_T_PLUS_ONE_AND_EXIT_CONTINUATION_ONLY"
    )


def test_monthly_2026_raw_files_are_not_authorized() -> None:
    m = _module()

    assert m.GENERATION3_2026_MONTHLY_RAW_FILES_AUTHORIZED is False


def test_loader_does_not_authorize_execution() -> None:
    m = _module()

    assert m.GENERATION3_RUNTIME_INVOCATION_AUTHORIZED is False
    assert m.GENERATION3_RESULT_MATERIALIZATION_AUTHORIZED is False
    assert m.GENERATION3_M145_AUTHORIZATION_CONSUMPTION_ALLOWED is False


def test_importing_loader_does_not_create_result() -> None:
    before_sha = _result_sha256()
    _module()
    assert before_sha == RESULT_SHA256
    assert _result_sha256() == RESULT_SHA256


def test_partition_identity_is_verified_before_parse(
    tmp_path,
    monkeypatch,
) -> None:
    m = _module()

    source = tmp_path / "observations_2016.parquet"
    source.write_bytes(b"mutated-production-bytes")

    partition = {
        "path": str(source),
        "year": 2016,
        "role": "PREDICATE_TIMESTAMP_CONDITION_BAR_ATR14",
        "sha256": "sha256:" + "0" * 64,
    }

    parse_attempted = False

    def forbidden_parse(*args, **kwargs):
        nonlocal parse_attempted
        parse_attempted = True
        raise AssertionError("parser must not run before identity verification")

    monkeypatch.setattr(m.pd, "read_parquet", forbidden_parse)

    import pytest

    with pytest.raises(
        RuntimeError,
        match="production input identity mismatch",
    ):
        m._verify_partition(
            partition,
            expected_year=2016,
            expected_role="PREDICATE_TIMESTAMP_CONDITION_BAR_ATR14",
        )

    assert parse_attempted is False


def test_partition_role_mismatch_fails_before_file_access(
    tmp_path,
) -> None:
    m = _module()

    missing = tmp_path / "does-not-matter.parquet"

    partition = {
        "path": str(missing),
        "year": 2016,
        "role": "WRONG_ROLE",
        "sha256": "sha256:" + "0" * 64,
    }

    import pytest

    with pytest.raises(
        RuntimeError,
        match="partition role mismatch",
    ):
        m._verify_partition(
            partition,
            expected_year=2016,
            expected_role="PREDICATE_TIMESTAMP_CONDITION_BAR_ATR14",
        )


def test_partition_year_mismatch_fails_before_file_access(
    tmp_path,
) -> None:
    m = _module()

    missing = tmp_path / "does-not-matter.csv"

    partition = {
        "path": str(missing),
        "year": 2017,
        "role": "T_PLUS_ONE_ENTRY_AND_BARRIER_BARS",
        "sha256": "sha256:" + "0" * 64,
    }

    import pytest

    with pytest.raises(
        RuntimeError,
        match="partition year mismatch",
    ):
        m._verify_partition(
            partition,
            expected_year=2016,
            expected_role="T_PLUS_ONE_ENTRY_AND_BARRIER_BARS",
        )


def test_loader_import_still_does_not_consume_m145() -> None:
    m = _module()

    assert m.GENERATION3_RUNTIME_INVOCATION_AUTHORIZED is False
    assert m.GENERATION3_RESULT_MATERIALIZATION_AUTHORIZED is False
    assert m.GENERATION3_M145_AUTHORIZATION_CONSUMPTION_ALLOWED is False
    assert _result_sha256() == RESULT_SHA256


def _bar(timestamp: datetime, close: float = 100.0) -> dict[str, object]:
    return {
        "timestamp": timestamp,
        "open": close,
        "high": close + 1.0,
        "low": close - 1.0,
        "close": close,
        "volume": 0.0,
    }


def test_dst_fallback_exact_copy_is_collapsed_without_sorting() -> None:
    m = _module()
    start = datetime(2019, 10, 27, 19, 0)
    first_hour = [
        _bar(start + timedelta(minutes=i), 100.0 + i)
        for i in range(60)
    ]
    after = _bar(datetime(2019, 10, 27, 20, 0), 200.0)

    canonical = m._canonicalize_exact_duplicate_rows_in_source_order(
        [*first_hour, *first_hour, after]
    )

    assert canonical == [*first_hour, after]
    timestamps = [row["timestamp"] for row in canonical]
    assert len(timestamps) == len(set(timestamps))
    assert all(left < right for left, right in zip(timestamps, timestamps[1:]))


def test_ordinary_rows_remain_in_original_order() -> None:
    m = _module()
    rows = [
        _bar(datetime(2019, 10, 28, 10, i), 100.0 + i)
        for i in range(3)
    ]
    assert m._canonicalize_exact_duplicate_rows_in_source_order(rows) == rows


def test_conflicting_duplicate_timestamp_fails_closed() -> None:
    m = _module()
    timestamp = datetime(2019, 10, 27, 19, 0)
    import pytest

    with pytest.raises(RuntimeError, match="conflicting duplicate timestamp"):
        m._canonicalize_exact_duplicate_rows_in_source_order(
            [_bar(timestamp, 100.0), _bar(timestamp, 101.0)]
        )


def test_genuine_decrease_still_fails_closed_without_sorting() -> None:
    m = _module()
    rows = [
        _bar(datetime(2019, 10, 27, 19, 1)),
        _bar(datetime(2019, 10, 27, 19, 0)),
    ]
    import pytest

    with pytest.raises(RuntimeError, match="not strictly increasing"):
        m._canonicalize_exact_duplicate_rows_in_source_order(rows)
