import pandas as pd

from src.research.signals.breakout import BreakoutSignalGenerator


def test_breakout_generates_signal():

    df = pd.DataFrame(
        {
            "high": [100, 101, 102],
            "close": [99, 102, 101],
        },
        index=pd.to_datetime(
            [
                "2024-01-01",
                "2024-01-02",
                "2024-01-03",
            ]
        ),
    )

    generator = BreakoutSignalGenerator()

    events = generator.generate(df)

    assert len(events) == 1

    assert events[0].signal_name == "breakout"

    assert events[0].direction == 1
