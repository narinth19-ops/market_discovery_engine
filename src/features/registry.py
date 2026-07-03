from __future__ import annotations

from src.features.base import Feature
from src.features.returns_feature import ReturnsFeature
from src.features.true_range_feature import TrueRangeFeature
from src.features.atr_feature import ATRFeature


FEATURE_REGISTRY: dict[str, type[Feature]] = {
    "returns": ReturnsFeature,
    "true_range": TrueRangeFeature,
    "atr": ATRFeature,
}


def list_features() -> list[str]:
    return sorted(FEATURE_REGISTRY.keys())


def create_feature(name: str) -> Feature:
    if name not in FEATURE_REGISTRY:
        raise ValueError(f"Unknown feature: {name}")

    return FEATURE_REGISTRY[name]()
