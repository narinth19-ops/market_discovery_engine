import pandas as pd

from scripts.run_baseline_candidate_stability import (
    run,
)


def test_run_baseline_candidate_stability_creates_output(
    tmp_path,
):
    registry_path = tmp_path / "registry.csv"
    output_path = tmp_path / "output.csv"

    pd.DataFrame(
        {
            "candidate": [
                "atr_regime=high",
            ]
        }
    ).to_csv(
        registry_path,
        index=False,
    )

    class StubRepository:
        def iter_years(self):
            yield (
                2015,
                pd.DataFrame(
                    {
                        "timestamp": [
                            "2015-01-01",
                        ],
                        "outcome_value": [
                            1.0,
                        ],
                        "outcome_metadata": [
                            {"atr": 1.0},
                        ],
                    }
                ),
            )

            yield (
                2016,
                pd.DataFrame(
                    {
                        "timestamp": [
                            "2016-01-01",
                        ],
                        "outcome_value": [
                            1.0,
                        ],
                        "outcome_metadata": [
                            {"atr": 1.1},
                        ],
                    }
                ),
            )

    class StubReport:
        def run_registry(
            self,
            *,
            registry,
            repository,
            partial_forward_years,
        ):
            assert partial_forward_years == {2026}
            return pd.DataFrame(
                {
                    "candidate": [
                        "atr_regime=high",
                    ],
                    "stability_score": [
                        1.0,
                    ],
                }
            )

    result = run(
        registry_path=registry_path,
        output_path=output_path,
        repository=StubRepository(),
        report=StubReport(),
        partial_forward_years={2026},
    )

    assert output_path.exists()
    assert isinstance(result, pd.DataFrame)
    assert "stability_score" in result.columns


def test_run_baseline_candidate_stability_uses_partial_forward_year_policy(
    tmp_path,
):
    registry_path = tmp_path / "registry.csv"
    output_path = tmp_path / "output.csv"

    pd.DataFrame(
        {
            "candidate": [
                "atr_regime=high",
            ]
        }
    ).to_csv(
        registry_path,
        index=False,
    )

    captured = {}

    class StubReport:
        def run_registry(
            self,
            *,
            registry,
            repository,
            partial_forward_years,
        ):
            captured["partial_forward_years"] = (
                partial_forward_years
            )

            return pd.DataFrame(
                {
                    "candidate": [
                        "atr_regime=high",
                    ],
                    "stability_score": [
                        1.0,
                    ],
                }
            )

    run(
        registry_path=registry_path,
        output_path=output_path,
        repository=object(),
        report=StubReport(),
    )

    assert captured["partial_forward_years"] == {
        2026,
    }
