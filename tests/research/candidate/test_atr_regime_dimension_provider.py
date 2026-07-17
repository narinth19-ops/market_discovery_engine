from src.research.candidate.atr_regime_dimension_provider import (
    ATRRegimeDimensionProvider,
)


def test_atr_regime_dimension_provider_returns_candidate_regimes() -> None:
    provider = ATRRegimeDimensionProvider()

    dimensions = provider.get_dimensions()

    assert dimensions == {
        "atr_regime": [
            "low",
            "mid",
            "high",
        ],
    }
