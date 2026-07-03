import pandas as pd

from src.market.session import assign_session
from src.market.session import get_session


def test_get_session():

    assert get_session(0) == "asia"
    assert get_session(3) == "asia"
    assert get_session(7) == "asia"

    assert get_session(8) == "london"
    assert get_session(12) == "london"
    assert get_session(15) == "london"

    assert get_session(16) == "new_york"
    assert get_session(20) == "new_york"
    assert get_session(23) == "new_york"


def test_assign_session():

    df = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01 01:00",
                    "2024-01-01 10:00",
                    "2024-01-01 18:00",
                ]
            )
        }
    )

    out = assign_session(df)

    assert "session" in out.columns

    assert out.loc[0, "session"] == "asia"
    assert out.loc[1, "session"] == "london"
    assert out.loc[2, "session"] == "new_york"
