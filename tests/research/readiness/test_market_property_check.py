import pytest

from src.research.market_properties.models import (
    ValidatedMarketProperty,
)

from src.research.market_properties.registry import (
    MarketPropertyRegistry,
)

from src.research.readiness.market_property_check import (
    MarketPropertyRegistryReadinessCheck,
)


def make_property(property_id):
    return ValidatedMarketProperty(
        property_id=property_id,
        property_name="TEST",
        market_state_definition="test",
        representative_candidate="test",
        evidence_level="TEST",
        confidence="HIGH",
    )


def test_market_property_registry_ready():

    registry = MarketPropertyRegistry(
        [
            make_property("PROPERTY_001"),
            make_property("PROPERTY_002"),
            make_property("PROPERTY_003"),
            make_property("PROPERTY_004"),
            make_property("PROPERTY_005"),
        ]
    )

    result = (
        MarketPropertyRegistryReadinessCheck()
        .validate(
            registry=registry,
        )
    )

    assert result.passed


def test_market_property_registry_missing():

    registry = MarketPropertyRegistry(
        [
            make_property("PROPERTY_001"),
        ]
    )

    result = (
        MarketPropertyRegistryReadinessCheck()
        .validate(
            registry=registry,
        )
    )

    assert not result.passed
    assert (
        "PROPERTY_002"
        in result.missing_properties
    )


def test_market_property_registry_none():

    result = (
        MarketPropertyRegistryReadinessCheck()
        .validate(
            registry=None,
        )
    )

    assert not result.passed
