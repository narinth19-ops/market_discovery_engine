from datetime import datetime, timedelta
import importlib

from src.research.strategy.fixed_hypothesis_backtest import CanonicalBar


def _module():
    return importlib.import_module(
        "src.research.strategy."
        "generation3_m145_authorized_historical_invocation"
    )


def _observation_rows():
    t0 = datetime(2020, 1, 1, 0, 0)
    return [
        {
            "timestamp": t0,
            "atr": 2.0,
            "breakout_strength_bucket": "Q2",
            "pdh_distance_bucket": "below",
            "session": "Asia",
            "range_compression_regime": "normal",
            "parkinson_volatility_regime": "normal",
        },
    ]


def _bar_rows():
    t0 = datetime(2020, 1, 1, 0, 0)
    rows = []
    for i in range(12):
        ts = t0 + timedelta(minutes=i)
        rows.append(
            {
                "timestamp": ts,
                "open": 100.0,
                "high": 101.0,
                "low": 99.0,
                "close": 100.0,
            }
        )
    return rows


def test_synthetic_orchestration_entrypoint_exists() -> None:
    m = _module()
    assert hasattr(
        m,
        "build_generation3_m145_historical_result_payload",
    )


def test_synthetic_orchestration_accepts_explicit_inputs_only() -> None:
    m = _module()

    payload = m.build_generation3_m145_historical_result_payload(
        observation_rows=_observation_rows(),
        canonical_bar_rows=_bar_rows(),
        runtime_implementation_identity="sha256:" + "1" * 64,
        runtime_input_preflight_identity="sha256:" + "2" * 64,
    )

    assert payload["qualified_direction"] == "SHORT"
    assert payload["qualified_hypothesis_count"] == 5


def test_synthetic_orchestration_preserves_all_six_cost_scenarios() -> None:
    m = _module()

    payload = m.build_generation3_m145_historical_result_payload(
        observation_rows=_observation_rows(),
        canonical_bar_rows=_bar_rows(),
        runtime_implementation_identity="sha256:" + "1" * 64,
        runtime_input_preflight_identity="sha256:" + "2" * 64,
    )

    assert payload["cost_scenarios"] == [
        "S00_EXPLICIT_ZERO",
        "S01_SPREAD",
        "S02_COMMISSION",
        "S03_SLIPPAGE",
        "S04_FINANCING",
        "S05_JOINT",
    ]


def test_synthetic_orchestration_materializes_exact_occurrences() -> None:
    m = _module()

    payload = m.build_generation3_m145_historical_result_payload(
        observation_rows=_observation_rows(),
        canonical_bar_rows=_bar_rows(),
        runtime_implementation_identity="sha256:" + "1" * 64,
        runtime_input_preflight_identity="sha256:" + "2" * 64,
    )

    assert isinstance(payload["hypothesis_results"], list)


def test_synthetic_orchestration_does_not_publish_result() -> None:
    m = _module()

    m.build_generation3_m145_historical_result_payload(
        observation_rows=_observation_rows(),
        canonical_bar_rows=_bar_rows(),
        runtime_implementation_identity="sha256:" + "1" * 64,
        runtime_input_preflight_identity="sha256:" + "2" * 64,
    )

    from pathlib import Path
    assert not Path(
        "results/strategy_research/generation_3/"
        "historical_evaluation_result.json"
    ).exists()


def test_synthetic_orchestration_emits_exact_5_by_6_cells() -> None:
    m = _module()

    payload = m.build_generation3_m145_historical_result_payload(
        observation_rows=_observation_rows(),
        canonical_bar_rows=_bar_rows(),
        runtime_implementation_identity="sha256:" + "1" * 64,
        runtime_input_preflight_identity="sha256:" + "2" * 64,
    )

    results = payload["hypothesis_results"]

    assert len(results) == 30

    hypothesis_ids = {
        item["strategy_hypothesis_id"]
        for item in results
    }
    assert hypothesis_ids == {
        "G3_DESIGN_02_V1",
        "G3_DESIGN_04_V1",
        "G3_DESIGN_07_V1",
        "G3_DESIGN_08_V1",
        "G3_DESIGN_10_V1",
    }

    scenarios = (
        "S00_EXPLICIT_ZERO",
        "S01_SPREAD",
        "S02_COMMISSION",
        "S03_SLIPPAGE",
        "S04_FINANCING",
        "S05_JOINT",
    )

    cells = [
        (
            item["strategy_hypothesis_id"],
            item["cost_scenario_id"],
        )
        for item in results
    ]

    assert len(set(cells)) == 30

    for hypothesis_id in hypothesis_ids:
        observed = [
            scenario
            for hid, scenario in cells
            if hid == hypothesis_id
        ]
        assert observed == list(scenarios)


def test_occurrences_do_not_cross_hypothesis_boundaries() -> None:
    m = _module()

    payload = m.build_generation3_m145_historical_result_payload(
        observation_rows=_observation_rows(),
        canonical_bar_rows=_bar_rows(),
        runtime_implementation_identity="sha256:" + "1" * 64,
        runtime_input_preflight_identity="sha256:" + "2" * 64,
    )

    results = payload["hypothesis_results"]

    for item in results:
        backtest = item["backtest_result"]
        expected_hid = item["strategy_hypothesis_id"]

        for trade in backtest["trades"]:
            assert trade["strategy_hypothesis_id"] == expected_hid

        for exclusion in backtest["exclusions"]:
            assert exclusion["strategy_hypothesis_id"] == expected_hid


def test_synthetic_payload_is_byte_semantically_deterministic() -> None:
    m = _module()

    kwargs = {
        "observation_rows": _observation_rows(),
        "canonical_bar_rows": _bar_rows(),
        "runtime_implementation_identity": "sha256:" + "1" * 64,
        "runtime_input_preflight_identity": "sha256:" + "2" * 64,
    }

    first = m.build_generation3_m145_historical_result_payload(**kwargs)
    second = m.build_generation3_m145_historical_result_payload(**kwargs)

    assert first == second
    assert (
        first["historical_evaluation_result_identity"]
        == second["historical_evaluation_result_identity"]
    )
