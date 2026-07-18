from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CandidateRegistryReadinessResult:
    registered_dimensions: tuple[str, ...]
    missing_dimensions: tuple[str, ...]
    empty_dimensions: tuple[str, ...]

    @property
    def passed(self) -> bool:
        return (
            not self.missing_dimensions
            and not self.empty_dimensions
        )


class CandidateRegistryReadinessCheck:
    def validate(
        self,
        *,
        provider_registry,
        required_dimensions: tuple[str, ...],
    ) -> CandidateRegistryReadinessResult:
        dimensions = provider_registry.get_dimensions()

        registered_dimensions = tuple(
            sorted(dimensions)
        )

        missing_dimensions = tuple(
            sorted(
                set(required_dimensions)
                - set(dimensions)
            )
        )

        empty_dimensions = tuple(
            sorted(
                name
                for name, values in dimensions.items()
                if not values
                and name in required_dimensions
            )
        )

        return CandidateRegistryReadinessResult(
            registered_dimensions=registered_dimensions,
            missing_dimensions=missing_dimensions,
            empty_dimensions=empty_dimensions,
        )
