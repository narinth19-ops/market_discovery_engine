from pathlib import Path

import pytest

from src.research.market_properties.loader import (
    load_market_property_registry,
)


def test_load_market_property_registry():

    registry = load_market_property_registry(
        Path(
            "results/validated_market_properties_registry.csv"
        )
    )

    properties = registry.all()

    assert len(properties) == 5


def test_loaded_property_fields():

    registry = load_market_property_registry(
        Path(
            "results/validated_market_properties_registry.csv"
        )
    )

    prop = registry.get(
        "PROPERTY_001"
    )

    assert (
        prop.property_name
        == "VOLATILITY_HIGH_STATE"
    )

    assert (
        prop.confidence
        == "HIGH"
    )


def test_missing_registry_file():

    with pytest.raises(FileNotFoundError):

        load_market_property_registry(
            Path(
                "missing_registry.csv"
            )
        )


def test_loaded_property_updates_after_stability_audit():

    registry = load_market_property_registry(
        Path(
            "results/validated_market_properties_registry.csv"
        )
    )

    q3 = registry.get(
        "PROPERTY_003"
    )

    assert (
        q3.evidence_level
        == "SECONDARY_INCREMENT"
    )

    range_property = registry.get(
        "PROPERTY_004"
    )

    assert (
        range_property.representative_candidate
        == "atr_regime=high__range_compression_regime=expanded"
    )
