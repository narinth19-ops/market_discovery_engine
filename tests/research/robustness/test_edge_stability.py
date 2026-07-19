import pandas as pd

from src.research.robustness.edge_stability import (
    EdgeStabilityValidator,
)


def test_edge_stability_calculates_survival():

    df = pd.DataFrame(
        {
            "candidate": [
                "EDGE_001",
                "EDGE_001",
                "EDGE_001",
                "EDGE_001",
            ],
            "test_year": [
                2017,
                2018,
                2019,
                2020,
            ],
            "mean_r": [
                0.02,
                0.03,
                -0.01,
                0.04,
            ],
            "count": [
                100,
                120,
                90,
                130,
            ],
        }
    )

    result = (
        EdgeStabilityValidator()
        .validate(df)
    )

    row = result.iloc[0]

    assert row["candidate"] == "EDGE_001"
    assert row["years_tested"] == 4
    assert row["survived_years"] == 3
    assert row["failed_years"] == 1
    assert row["survival_ratio"] == 0.75


def test_edge_stability_supports_multiple_candidates():

    df = pd.DataFrame(
        {
            "candidate": [
                "EDGE_A",
                "EDGE_A",
                "EDGE_B",
                "EDGE_B",
            ],
            "test_year": [
                2019,
                2020,
                2019,
                2020,
            ],
            "mean_r": [
                0.02,
                -0.01,
                0.03,
                0.04,
            ],
            "count": [
                100,
                120,
                80,
                90,
            ],
        }
    )

    result = (
        EdgeStabilityValidator()
        .validate(df)
    )

    assert len(result) == 2

    edge_a = result[
        result["candidate"] == "EDGE_A"
    ].iloc[0]

    assert edge_a["survived_years"] == 1
    assert edge_a["failed_years"] == 1


def test_edge_stability_empty_dataframe():

    df = pd.DataFrame(
        columns=[
            "candidate",
            "test_year",
            "mean_r",
            "count",
        ]
    )

    result = (
        EdgeStabilityValidator()
        .validate(df)
    )

    assert result.empty


def test_edge_stability_requires_columns():

    df = pd.DataFrame(
        {
            "candidate": [
                "EDGE_A",
            ],
        }
    )

    try:
        EdgeStabilityValidator().validate(df)
        assert False
    except ValueError as exc:
        assert "Missing required columns" in str(exc)
