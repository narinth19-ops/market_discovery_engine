import pandas as pd

from src.research.group_comparison import GroupComparisonResearch


def test_group_comparison_runs():
    df = pd.DataFrame(
        {
            "group": ["a", "a", "b", "b"],
            "return": [0.01, 0.02, -0.01, -0.02],
        }
    )

    research = GroupComparisonResearch(
        name="test_group",
        group_column="group",
        value_column="return",
        group_a="a",
        group_b="b",
    )

    result = research.run(df)

    assert result.hypothesis == "test_group"
    assert result.sample_size == 4
    assert isinstance(result.statistic, float)
    assert isinstance(result.p_value, float)
    assert isinstance(result.significant, bool)
    assert "cohen_d" in result.notes
