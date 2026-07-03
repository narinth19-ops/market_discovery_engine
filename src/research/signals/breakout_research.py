from __future__ import annotations

import pandas as pd
from scipy.stats import ttest_1samp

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

        if len(returns) < 2:
            statistic = 0.0
            p_value = 1.0
            significant = False
            notes = "Not enough breakout observations for statistical test."
        else:
            test = ttest_1samp(
                returns,
                popmean=0.0,
                alternative="greater",
            )
            statistic = float(test.statistic)
            p_value = float(test.pvalue)
            significant = bool(p_value < 0.05)
            notes = "One-sample t-test: breakout forward return mean > 0."

        return ResearchResult(
            hypothesis=self.name,
            sample_size=len(returns),
            statistic=statistic,
            p_value=p_value,
            significant=significant,
            notes=notes,
            mean=float(returns.mean()),
            median=float(returns.median()),
            std=float(returns.std()),
            win_rate=float((returns > 0).mean()),
        )
