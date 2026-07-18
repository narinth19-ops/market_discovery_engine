from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence

from src.research.candidate.defaults import (
    signal_filters_to_base_filters,
)


@dataclass(frozen=True)
class DiscoveryConfigReadinessResult:
    configured_dimensions: tuple[str, ...]
    missing_dimensions: tuple[str, ...]
    empty_dimensions: tuple[str, ...]
    invalid_filters: tuple[str, ...]
    invalid_max_depth: bool

    @property
    def passed(self) -> bool:
        return (
            not self.missing_dimensions
            and not self.empty_dimensions
            and not self.invalid_filters
            and not self.invalid_max_depth
        )


class DiscoveryConfigReadinessCheck:
    def validate(
        self,
        *,
        config,
        available_dimensions: Mapping[str, Sequence[Any]],
    ) -> DiscoveryConfigReadinessResult:
        configured_dimensions = tuple(
            sorted(config.dimensions)
        )

        missing_dimensions = tuple(
            sorted(
                set(config.dimensions)
                - set(available_dimensions)
            )
        )

        empty_dimensions = tuple(
            sorted(
                name
                for name, values in config.dimensions.items()
                if not values
            )
        )

        invalid_filters: set[str] = set()

        try:
            base_filters = signal_filters_to_base_filters(
                config.signal_filters
            )
        except ValueError:
            invalid_filters.update(
                filter_data.get("name", "unknown")
                for filter_data in config.signal_filters
            )
            base_filters = {}

        for dimension, value in base_filters.items():
            if dimension not in config.dimensions:
                invalid_filters.add(dimension)
                continue

            if value not in config.dimensions[dimension]:
                invalid_filters.add(dimension)

        invalid_max_depth = (
            config.max_depth is not None
            and config.max_depth < 1
        )

        return DiscoveryConfigReadinessResult(
            configured_dimensions=configured_dimensions,
            missing_dimensions=missing_dimensions,
            empty_dimensions=empty_dimensions,
            invalid_filters=tuple(
                sorted(invalid_filters)
            ),
            invalid_max_depth=invalid_max_depth,
        )
