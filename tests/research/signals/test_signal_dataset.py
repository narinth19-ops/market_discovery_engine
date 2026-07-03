from __future__ import annotations

from src.research.dataset import ResearchDataset
from src.research.signals.dataset import SignalObservationDataset


def test_signal_dataset_is_research_dataset():
    dataset = SignalObservationDataset([])

    assert isinstance(dataset, ResearchDataset)


def test_signal_dataset_to_dataframe_matches_as_dataframe():
    dataset = SignalObservationDataset([])

    result = dataset.to_dataframe()

    assert result.equals(dataset.as_dataframe())
