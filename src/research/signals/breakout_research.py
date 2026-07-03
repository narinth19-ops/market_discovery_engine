from __future__ import annotations

import pandas as pd

from src.research.base import ResearchHypothesis, ensure_research_dataset
from src.research.dataset import ResearchDataset
from src.research.result import ResearchResult
from src.research.signals.breakout import BreakoutSignalGenerator
from src.research.signals.forward_return import ForwardReturnOutcomeGenerator
from src.research.signals.observation_builder import SignalObservationBuilder
from src.research.signals.pipeline import SignalPipeline


class BreakoutSignalResearch(ResearchHypothesis):
    def __init__(self, horizon: int = 1):
        self.horizon = horizon

    @property
    def name(self) -> str:
        return f"breakout_signal_h{self.horizon}"

    def run(self, data: pd.DataFrame | ResearchDataset) -> ResearchResult:
        dataset = ensure_research_dataset(data)
        frame = dataset.to_dataframe()

        pipeline = SignalPipeline(
            signal_generator=BreakoutSignalGenerator(),
            forward_outcome_generator=ForwardReturnOutcomeGenerator(
                horizon=self.horizon,
            ),
            observation_builder=SignalObservationBuilder(),
        )

        observations = pipeline.run(frame)
        result_frame = observations.to_frame()

        if result_frame.empty:
            return ResearchResult(
                hypothesis=self.name,
                sample_size=0,
                statistic=0.0,
                p_value=1.0,
                significant=False,
                notes="No breakout signals found.",
                mean=None,
                median=None,
                std=None,
                win_rate=None,
            )

        returns = result_frame["outcome_value"].dropna()

        return ResearchResult(
            hypothesis=self.name,
            sample_size=len(returns),
            statistic=float(returns.mean()),
            p_value=1.0,
            significant=False,
            notes="Previous-high breakout forward return research.",
            mean=float(returns.mean()),
            median=float(returns.median()),
            std=float(returns.std()),
            win_rate=float((returns > 0).mean()),
        )
