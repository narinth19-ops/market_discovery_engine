import pandas as pd

from src.research.base import ResearchHypothesis
from src.research.result import ResearchResult


class DummyHypothesis(ResearchHypothesis):

    @property
    def name(self):
        return "dummy"

    def run(self, df):

        return ResearchResult(
            hypothesis=self.name,
            sample_size=len(df),
            statistic=1.0,
            p_value=0.01,
            significant=True,
        )


def test_research_base():

    h = DummyHypothesis()

    result = h.run(
        pd.DataFrame(
            {
                "x": [1, 2, 3]
            }
        )
    )

    assert result.hypothesis == "dummy"

    assert result.sample_size == 3

    assert result.significant
