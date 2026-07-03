import pandas as pd

from src.research.pipeline import ResearchPipeline


def test_pipeline_from_names():
    df = pd.DataFrame(
        {
            "timestamp": pd.date_range(
                "2024-01-01",
                periods=48,
                freq="h",
            ),
            "return": [0.01] * 48,
        }
    )

    pipeline = ResearchPipeline.from_names(
        [
            "session_effect",
            "weekday_effect",
            "month_effect",
        ]
    )

    results = pipeline.run(df)

    assert len(results) == 3


def test_pipeline_from_config():
    df = pd.DataFrame(
        {
            "timestamp": pd.date_range(
                "2024-01-01",
                periods=48,
                freq="h",
            ),
            "return": [0.01] * 48,
        }
    )

    pipeline = ResearchPipeline.from_config(
        "configs/research.yaml"
    )

    results = pipeline.run(df)

    assert len(results) == 3
