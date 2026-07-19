from dataclasses import FrozenInstanceError

import pytest

from src.research.market_properties.models import (
    ValidatedMarketProperty,
)


def test_validated_market_property_creation():
    prop = ValidatedMarketProperty(
        property_id="PROPERTY_001",
        property_name="VOLATILITY_HIGH_STATE",
        market_state_definition="atr_regime=high",
        representative_candidate="atr_regime=high",
        evidence_level="BASE_STATE",
        confidence="HIGH",
    )

    assert prop.property_id == "PROPERTY_001"
    assert prop.property_name == "VOLATILITY_HIGH_STATE"


def test_validated_market_property_is_immutable():
    prop = ValidatedMarketProperty(
        property_id="PROPERTY_001",
        property_name="VOLATILITY_HIGH_STATE",
        market_state_definition="atr_regime=high",
        representative_candidate="atr_regime=high",
        evidence_level="BASE_STATE",
        confidence="HIGH",
    )

    with pytest.raises(FrozenInstanceError):
        prop.confidence = "LOW"
