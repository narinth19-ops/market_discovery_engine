import pandas as pd

from src.research.base import ResearchHypothesis
from src.research.result import ResearchResult
from src.research.runner import ResearchRunner


class DummyOne(ResearchHypothesis):

    @property
    def name(self):
        return "one"

    def run(self, df):

        return ResearchResult(
            hypothesis=self.name,
            sample_size=len(df),
            statistic=1,
            p_value=0.01,
            significant=True,
        )


class DummyTwo(ResearchHypothesis):

    @property
    def name(self):
        return "two"

    def run(self, df):

        return ResearchResult(
            hypothesis=self.name,
            sample_size=len(df),
            statistic=2,
            p_value=0.02,
            significant=False,
        )


def test_runner_multiple_hypotheses():

    runner = ResearchRunner()

    runner.add(DummyOne())
    runner.add(DummyTwo())

    results = runner.run(
        pd.DataFrame(
            {
                "x": [1, 2, 3]
            }
        )
    )

    assert len(results) == 2

    assert results[0].hypothesis == "one"

    assert results[1].hypothesis == "two"
