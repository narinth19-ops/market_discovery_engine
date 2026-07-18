from src.research.candidate.range_compression_regime_dimension_provider import (
    RangeCompressionRegimeDimensionProvider,
)


def test_range_compression_regime_dimension_provider_returns_candidate_regimes() -> None:
    provider = RangeCompressionRegimeDimensionProvider()

    dimensions = provider.get_dimensions()

    assert dimensions == {
        "range_compression_regime": [
            "compressed",
            "normal",
            "expanded",
        ],
    }
