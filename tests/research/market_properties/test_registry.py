import pytest

from src.research.market_properties.models import (
    ValidatedMarketProperty,
)
from src.research.market_properties.registry import (
    MarketPropertyRegistry,
)


def make_property(property_id):
    return ValidatedMarketProperty(
        property_id=property_id,
        property_name="TEST_PROPERTY",
        market_state_definition="test=value",
        representative_candidate="test=value",
        evidence_level="TEST",
        confidence="TEST",
    )


def test_registry_lists_properties():
    registry = MarketPropertyRegistry(
        [
            make_property("PROPERTY_001"),
            make_property("PROPERTY_002"),
        ]
    )

    properties = registry.all()

    assert len(properties) == 2


def test_registry_get_property():
    registry = MarketPropertyRegistry(
        [
            make_property("PROPERTY_001"),
        ]
    )

    prop = registry.get(
        "PROPERTY_001"
    )

    assert prop.property_id == "PROPERTY_001"


def test_registry_unknown_property_raises():
    registry = MarketPropertyRegistry([])

    with pytest.raises(ValueError):
        registry.get(
            "UNKNOWN"
        )
