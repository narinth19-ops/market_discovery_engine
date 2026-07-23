from __future__ import annotations

import pandas as pd

from src.research.candidate.walk_forward_expansion_adapter import (
    WalkForwardExpansionAdapter,
)


def make_observations_by_year() -> dict[int, pd.DataFrame]:
    return {
        2020: pd.DataFrame(
            {
                "timestamp": pd.to_datetime(
                    [
                        "2020-01-06 01:00:00",
                        "2020-01-06 09:00:00",
                    ]
                ),
                "outcome_value": [
                    0.50,
                    0.50,
                ],
                "outcome_metadata": [
                    {"atr": 10.0},
                    {"atr": 10.0},
                ],
            }
        ),
        2021: pd.DataFrame(
            {
                "timestamp": pd.to_datetime(
                    [
                        "2021-01-04 01:00:00",
                        "2021-01-04 09:00:00",
                    ]
                ),
                "outcome_value": [
                    1.0,
                    -1.0,
                ],
                "outcome_metadata": [
                    {"atr": 11.0},
                    {"atr": 12.0},
                ],
            }
        ),
    }


def make_candidates() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "candidate": [
                "session=asia",
                "session=london",
            ],
            "expanded_filter": [
                {"session": "asia"},
                {"session": "london"},
            ],
        }
    )


def test_run_multiple_candidates() -> None:
    adapter = WalkForwardExpansionAdapter()

    result = adapter.run(
        candidates=make_candidates(),
        observations_by_year=make_observations_by_year(),
    )

    assert result["candidate"].tolist() == [
        "session=asia",
        "session=london",
    ]

    assert result["count"].tolist() == [
        1,
        1,
    ]

    assert result["mean_r"].tolist() == [
        1.0,
        -1.0,
    ]


def test_run_empty_candidates_returns_empty_frame() -> None:
    candidates = pd.DataFrame(
        columns=[
            "candidate",
            "expanded_filter",
        ]
    )

    adapter = WalkForwardExpansionAdapter()

    result = adapter.run(
        candidates=candidates,
        observations_by_year={},
    )

    assert result.empty


def test_run_opens_new_year_stream_for_each_candidate(
    monkeypatch,
) -> None:
    import src.research.candidate.walk_forward_expansion_adapter as module

    class SpyWalkForward:
        instances: list["SpyWalkForward"] = []

        def __init__(self) -> None:
            self.processed_years: list[int] = []
            self.__class__.instances.append(self)

        def process_year(
            self,
            year: int,
            observations: pd.DataFrame,
            candidate_filter=None,
        ) -> None:
            self.processed_years.append(year)

        def finalize(self) -> pd.DataFrame:
            return pd.DataFrame(
                {
                    "test_year": [2021],
                    "count": [1],
                    "mean_r": [0.5],
                }
            )

    stream_calls = 0
    observations_by_year = make_observations_by_year()

    def observation_stream_factory():
        nonlocal stream_calls
        stream_calls += 1

        for year, observations in sorted(
            observations_by_year.items()
        ):
            yield year, observations

    monkeypatch.setattr(
        module,
        "IncrementalWalkForward",
        SpyWalkForward,
    )

    result = module.WalkForwardExpansionAdapter().run(
        candidates=make_candidates(),
        observations_by_year=observation_stream_factory,
    )

    assert stream_calls == 2
    assert len(SpyWalkForward.instances) == 2

    assert (
        SpyWalkForward.instances[0].processed_years
        == [2020, 2021]
    )
    assert (
        SpyWalkForward.instances[1].processed_years
        == [2020, 2021]
    )

    assert result["candidate"].tolist() == [
        "session=asia",
        "session=london",
    ]


def test_run_skips_candidate_with_only_zero_trade_rows(
    monkeypatch,
) -> None:
    import src.research.candidate.walk_forward_expansion_adapter as module

    class ZeroTradeWalkForward:
        def process_year(
            self,
            year: int,
            observations: pd.DataFrame,
            candidate_filter=None,
        ) -> None:
            return None

        def finalize(self) -> pd.DataFrame:
            return pd.DataFrame(
                {
                    "test_year": [
                        2021,
                        2022,
                    ],
                    "count": [
                        0,
                        0,
                    ],
                    "mean_r": [
                        float("nan"),
                        float("nan"),
                    ],
                    "profit_factor": [
                        float("nan"),
                        float("nan"),
                    ],
                }
            )

    monkeypatch.setattr(
        module,
        "IncrementalWalkForward",
        ZeroTradeWalkForward,
    )

    result = module.WalkForwardExpansionAdapter().run(
        candidates=pd.DataFrame(
            {
                "candidate": [
                    "session=asia",
                ],
                "expanded_filter": [
                    {
                        "session": "asia",
                    }
                ],
            }
        ),
        observations_by_year={
            2020: pd.DataFrame(),
            2021: pd.DataFrame(),
            2022: pd.DataFrame(),
        },
    )

    assert result.empty
