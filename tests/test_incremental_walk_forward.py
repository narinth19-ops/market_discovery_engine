import pandas as pd

from src.research.walk_forward.incremental import (
    IncrementalWalkForward,
)


def test_finalize_returns_dataframe():

    engine = IncrementalWalkForward()

    result = engine.finalize()

    assert isinstance(result, pd.DataFrame)
