import pandas as pd

from src.research.reporting.baseline_candidate_stability import (
    BaselineCandidateStability,
)


def test_baseline_candidate_stability_can_be_created():
    report = BaselineCandidateStability()

    assert report is not None


def test_baseline_candidate_stability_parses_candidate_filter():
    report = BaselineCandidateStability()

    result = report.parse_candidate(
        "atr_regime=high__range_compression_regime=normal"
    )

    assert result == {
        "atr_regime": "high",
        "range_compression_regime": "normal",
    }



def test_baseline_candidate_stability_runs_walk_forward():
    report = BaselineCandidateStability()

    observations = {
        2015: pd.DataFrame(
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
        2016: pd.DataFrame(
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
    }

    result = report.run_candidate(
        candidate="atr_regime=high",
        observations_by_year=observations.items(),
    )

    assert isinstance(result, pd.DataFrame)


def test_baseline_candidate_stability_uses_repository_iterator():
    report = BaselineCandidateStability()

    class StubRepository:
        def __init__(self):
            self.called = False

        def iter_years(self):
            self.called = True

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

    repository = StubRepository()

    result = report.run_candidate_from_repository(
        candidate="atr_regime=high",
        repository=repository,
    )

    assert repository.called is True
    assert isinstance(result, pd.DataFrame)





def test_baseline_candidate_stability_excludes_partial_forward_years():
    report = BaselineCandidateStability()

    class StubRepository:
        def iter_years(self):
            for year in [2015, 2016, 2026]:
                yield (
                    year,
                    pd.DataFrame(
                        {
                            "timestamp": [
                                f"{year}-01-01",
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

    result = report.run_candidate_from_repository(
        candidate="atr_regime=high",
        repository=StubRepository(),
        partial_forward_years={2026},
    )

    assert 2026 not in (
        result["test_year"].tolist()
    )

def test_baseline_candidate_stability_builds_stability_report():
    report = BaselineCandidateStability()

    walk_forward = pd.DataFrame(
        {
            "candidate": [
                "atr_regime=high",
                "atr_regime=high",
            ],
            "train_start_year": [
                2015,
                2015,
            ],
            "train_end_year": [
                2015,
                2016,
            ],
            "test_year": [
                2016,
                2017,
            ],
            "mean_r": [
                0.02,
                0.03,
            ],
            "count": [
                100,
                120,
            ],
        }
    )

    result = report.build_stability_report(
        walk_forward
    )

    assert "stability_score" in result.columns
    assert len(result) == 1


def test_baseline_candidate_stability_registry_forwards_partial_forward_years():
    report = BaselineCandidateStability()

    registry = pd.DataFrame(
        {
            "candidate": [
                "atr_regime=high",
            ]
        }
    )

    class StubWorkflow(BaselineCandidateStability):
        def run_candidate_from_repository(
            self,
            *,
            candidate,
            repository,
            partial_forward_years=None,
        ):
            assert partial_forward_years == {2026}

            return pd.DataFrame(
                {
                    "candidate": [
                        candidate,
                    ],
                    "train_start_year": [
                        2015,
                    ],
                    "train_end_year": [
                        2015,
                    ],
                    "test_year": [
                        2016,
                    ],
                    "mean_r": [
                        0.02,
                    ],
                    "count": [
                        100,
                    ],
                }
            )

    report = StubWorkflow()

    result = report.run_registry(
        registry=registry,
        repository=None,
        partial_forward_years={2026},
    )

    assert "stability_score" in result.columns


def test_baseline_candidate_stability_runs_registry():
    report = BaselineCandidateStability()

    registry = pd.DataFrame(
        {
            "candidate": [
                "atr_regime=high",
            ]
        }
    )

    class StubWorkflow(BaselineCandidateStability):
        def run_candidate_from_repository(
            self,
            *,
            candidate,
            repository,
            partial_forward_years=None,
        ):
            return pd.DataFrame(
                {
                    "candidate": [
                        candidate,
                    ],
                    "train_start_year": [
                        2015,
                    ],
                    "train_end_year": [
                        2015,
                    ],
                    "test_year": [
                        2016,
                    ],
                    "mean_r": [
                        0.02,
                    ],
                    "count": [
                        100,
                    ],
                }
            )

    report = StubWorkflow()

    result = report.run_registry(
        registry=registry,
        repository=None,
    )

    assert "stability_score" in result.columns
    assert len(result) == 1
