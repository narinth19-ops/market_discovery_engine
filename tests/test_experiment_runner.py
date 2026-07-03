import duckdb
import pandas as pd

from src.database.repository import MarketDataRepository
from src.experiment.runner import ExperimentRunner
from src.features.pipeline import FeaturePipeline


def test_experiment_runner_build_dataset():
    con = duckdb.connect(":memory:")

    con.execute("""
        CREATE TABLE price_bar(
            symbol TEXT,
            timeframe TEXT,
            timestamp TIMESTAMP,
            open DOUBLE,
            high DOUBLE,
            low DOUBLE,
            close DOUBLE,
            volume DOUBLE,
            source TEXT
        )
    """)

    con.execute("""
        CREATE TABLE dataset (
            dataset_id INTEGER PRIMARY KEY,
            symbol TEXT NOT NULL,
            timeframe TEXT NOT NULL,
            source TEXT NOT NULL,
            timezone TEXT NOT NULL,
            first_bar TIMESTAMP,
            last_bar TIMESTAMP,
            row_count BIGINT DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    repo = MarketDataRepository(con)

    bars = pd.DataFrame(
        {
            "symbol": ["XAUUSD", "XAUUSD", "XAUUSD"],
            "timeframe": ["1h", "1h", "1h"],
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01 00:00:00",
                    "2024-01-01 01:00:00",
                    "2024-01-01 02:00:00",
                ],
                utc=True,
            ),
            "open": [100.0, 101.0, 102.0],
            "high": [105.0, 106.0, 107.0],
            "low": [99.0, 100.0, 101.0],
            "close": [102.0, 103.0, 104.0],
            "volume": [0.0, 0.0, 0.0],
            "source": ["histdata", "histdata", "histdata"],
        }
    )

    repo.insert_bars(bars)

    pipeline = FeaturePipeline.from_names(
        [
            "returns",
            "true_range",
            "atr",
        ]
    )

    runner = ExperimentRunner(repo, pipeline)

    df = runner.build_dataset(
        symbol="XAUUSD",
        timeframe="1h",
        source="histdata",
    )

    assert len(df) == 3
    assert "return" in df.columns
    assert "log_return" in df.columns
    assert "true_range" in df.columns
    assert "atr_14" in df.columns
