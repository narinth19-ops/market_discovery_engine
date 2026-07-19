from __future__ import annotations

from collections.abc import Iterable

from src.research.market_properties.models import (
    ValidatedMarketProperty,
)


class MarketPropertyRegistry:

    def __init__(
        self,
        properties: Iterable[ValidatedMarketProperty],
    ) -> None:
        self._properties = {
            prop.property_id: prop
            for prop in properties
        }

    def all(self) -> list[ValidatedMarketProperty]:
        return list(
            self._properties.values()
        )

    def get(
        self,
        property_id: str,
    ) -> ValidatedMarketProperty:

        if property_id not in self._properties:
            raise ValueError(
                f"Unknown market property: {property_id}"
            )

        return self._properties[property_id]
