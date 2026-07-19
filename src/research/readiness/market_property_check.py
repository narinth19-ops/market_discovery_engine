from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MarketPropertyRegistryReadinessResult:
    missing_properties: tuple[str, ...]
    registry_available: bool

    @property
    def passed(self) -> bool:
        return (
            self.registry_available
            and not self.missing_properties
        )


class MarketPropertyRegistryReadinessCheck:

    REQUIRED_PROPERTIES = (
        "PROPERTY_001",
        "PROPERTY_002",
        "PROPERTY_003",
        "PROPERTY_004",
        "PROPERTY_005",
    )

    def validate(
        self,
        *,
        registry,
    ) -> MarketPropertyRegistryReadinessResult:

        if registry is None:
            return MarketPropertyRegistryReadinessResult(
                missing_properties=self.REQUIRED_PROPERTIES,
                registry_available=False,
            )

        available_properties = {
            prop.property_id
            for prop in registry.all()
        }

        missing_properties = tuple(
            property_id
            for property_id in self.REQUIRED_PROPERTIES
            if property_id not in available_properties
        )

        return MarketPropertyRegistryReadinessResult(
            missing_properties=missing_properties,
            registry_available=True,
        )
