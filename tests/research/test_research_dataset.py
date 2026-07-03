from __future__ import annotations

import pandas as pd

from src.research.dataset import DataFrameResearchDataset, ResearchDataset


def test_dataframe_research_dataset_is_research_dataset():
    data = pd.DataFrame(
        {
            "close": [100.0, 101.0],
            "return": [0.0, 0.01],
        }
    )

    dataset = DataFrameResearchDataset(data)

    assert isinstance(dataset, ResearchDataset)


def test_dataframe_research_dataset_returns_dataframe_copy():
    data = pd.DataFrame(
        {
            "close": [100.0, 101.0],
            "return": [0.0, 0.01],
        }
    )

    dataset = DataFrameResearchDataset(data)
    result = dataset.to_dataframe()

    assert result.equals(data)
    assert result is not data
