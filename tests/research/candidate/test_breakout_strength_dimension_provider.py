from src.research.candidate.breakout_strength_dimension_provider import (
    BreakoutStrengthDimensionProvider,
)


def test_breakout_strength_dimension_provider_returns_quantile_buckets():
    provider = BreakoutStrengthDimensionProvider()

    dimensions = provider.get_dimensions()

    assert dimensions == {
        "breakout_strength_bucket": ["Q1", "Q2", "Q3", "Q4"]
    }
