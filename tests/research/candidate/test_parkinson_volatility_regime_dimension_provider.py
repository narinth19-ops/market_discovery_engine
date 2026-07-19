from src.research.candidate.parkinson_volatility_regime_dimension_provider import (
    ParkinsonVolatilityRegimeDimensionProvider,
)


def test_parkinson_volatility_regime_dimension_provider_returns_candidate_regimes() -> None:
    provider = ParkinsonVolatilityRegimeDimensionProvider()

    dimensions = provider.get_dimensions()

    assert dimensions == {
        "parkinson_volatility_regime": [
            "low",
            "normal",
            "high",
        ],
    }
