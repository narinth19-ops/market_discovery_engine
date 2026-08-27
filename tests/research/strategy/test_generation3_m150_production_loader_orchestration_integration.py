from datetime import datetime
import hashlib
import importlib
import inspect
from pathlib import Path


RESULT_PATH = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)
RESULT_SHA256 = (
    "d9724b6159fbf44870e944390f8e36644e46044bf02ef2037cb697a2c8068fc0"
)


def _result_sha256() -> str:
    return hashlib.sha256(RESULT_PATH.read_bytes()).hexdigest()

EXPECTED_HYPOTHESES = (
    "G3_DESIGN_02_V1",
    "G3_DESIGN_04_V1",
    "G3_DESIGN_07_V1",
    "G3_DESIGN_08_V1",
    "G3_DESIGN_10_V1",
)

EXPECTED_SCENARIOS = (
    "S00_EXPLICIT_ZERO",
    "S01_SPREAD",
    "S02_COMMISSION",
    "S03_SLIPPAGE",
    "S04_FINANCING",
    "S05_JOINT",
)


def _module():
    return importlib.import_module(
        "src.research.strategy."
        "generation3_m150_production_loader_orchestration_integration"
    )


def test_m150_production_loader_orchestration_boundary(monkeypatch) -> None:
    m = _module()

    entrypoint_name = (
        "build_generation3_m150_production_historical_result_payload"
    )
    assert hasattr(m, entrypoint_name)

    entrypoint = getattr(m, entrypoint_name)

    # No caller-controlled scientific overrides.
    assert tuple(inspect.signature(entrypoint).parameters) == ()

    t0 = datetime(2020, 1, 1, 0, 0)

    observation_rows = (
        {
            "timestamp": t0,
            "atr": 2.0,
            "breakout_strength_bucket": "Q2",
            "pdh_distance_bucket": "below",
            "session": "Asia",
            "range_compression_regime": "normal",
            "parkinson_volatility_regime": "normal",
        },
    )
    calibration_rows = (
        {
            **observation_rows[0],
            "timestamp": datetime(2015, 1, 1, 0, 0),
        },
    )

    canonical_bar_rows = (
        {
            "timestamp": t0,
            "open": 100.0,
            "high": 101.0,
            "low": 99.0,
            "close": 100.0,
        },
    )

    expected_observation_rows = observation_rows
    expected_calibration_rows = calibration_rows
    expected_canonical_bar_rows = canonical_bar_rows

    calls = {
        "observation_loader": 0,
        "calibration_loader": 0,
        "regime_materializer": 0,
        "bar_loader": 0,
        "payload_builder": 0,
    }

    def fake_observation_loader():
        calls["observation_loader"] += 1
        return observation_rows

    def fake_calibration_loader():
        calls["calibration_loader"] += 1
        return calibration_rows

    def fake_regime_materializer(*, calibration_rows, runtime_rows):
        calls["regime_materializer"] += 1
        assert calibration_rows is expected_calibration_rows
        assert runtime_rows is expected_observation_rows
        return runtime_rows

    def fake_bar_loader():
        calls["bar_loader"] += 1
        return canonical_bar_rows

    def fake_payload_builder(
        *,
        observation_rows,
        canonical_bar_rows,
        runtime_implementation_identity,
        runtime_input_preflight_identity,
    ):
        calls["payload_builder"] += 1

        assert observation_rows is expected_observation_rows
        assert canonical_bar_rows is expected_canonical_bar_rows

        assert runtime_implementation_identity.startswith("sha256:")
        assert runtime_input_preflight_identity.startswith("sha256:")

        return {
            "qualified_direction": "SHORT",
            "qualified_hypothesis_count": 5,
            "hypothesis_results": [
                {
                    "strategy_hypothesis_id": hypothesis_id,
                    "cost_scenario_id": scenario_id,
                }
                for hypothesis_id in EXPECTED_HYPOTHESES
                for scenario_id in EXPECTED_SCENARIOS
            ],
        }

    monkeypatch.setattr(
        m,
        "load_generation3_m145_production_observation_rows",
        fake_observation_loader,
        raising=False,
    )
    monkeypatch.setattr(
        m,
        "load_generation3_m145_production_calibration_observation_rows",
        fake_calibration_loader,
    )
    monkeypatch.setattr(
        m,
        "materialize_generation3_production_observation_regimes",
        fake_regime_materializer,
    )
    monkeypatch.setattr(
        m,
        "load_generation3_m145_production_canonical_bar_rows",
        fake_bar_loader,
        raising=False,
    )
    monkeypatch.setattr(
        m,
        "build_generation3_m145_historical_result_payload",
        fake_payload_builder,
    )

    before_sha = _result_sha256()

    payload = entrypoint()

    assert calls == {
        "observation_loader": 1,
        "calibration_loader": 1,
        "regime_materializer": 1,
        "bar_loader": 1,
        "payload_builder": 1,
    }

    assert payload["qualified_direction"] == "SHORT"
    assert payload["qualified_hypothesis_count"] == 5

    cells = [
        (
            item["strategy_hypothesis_id"],
            item["cost_scenario_id"],
        )
        for item in payload["hypothesis_results"]
    ]

    assert cells == [
        (hypothesis_id, scenario_id)
        for hypothesis_id in EXPECTED_HYPOTHESES
        for scenario_id in EXPECTED_SCENARIOS
    ]

    # M150 is construction/integration only.
    assert before_sha == RESULT_SHA256
    assert _result_sha256() == RESULT_SHA256


def test_m150_boundary_does_not_expose_execution_or_publication() -> None:
    m = _module()

    entrypoint_name = (
        "build_generation3_m150_production_historical_result_payload"
    )
    assert hasattr(m, entrypoint_name)

    before_sha = _result_sha256()

    # M150 must not expose the one-shot execution surface.
    assert not hasattr(
        m,
        "orchestrate_generation3_m145_historical_evaluation_once",
    )
    assert not hasattr(
        m,
        "execute_generation3_m145_authorized_historical_evaluation_once",
    )

    assert m.GENERATION3_M150_EXECUTION_AUTHORIZED is False
    assert m.GENERATION3_M150_RESULT_PUBLICATION_AUTHORIZED is False
    assert (
        m.GENERATION3_M150_M145_AUTHORIZATION_CONSUMPTION_ALLOWED
        is False
    )

    assert before_sha == RESULT_SHA256
    assert _result_sha256() == RESULT_SHA256
