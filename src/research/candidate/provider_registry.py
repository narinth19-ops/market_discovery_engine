from __future__ import annotations

from typing import Any

from src.research.candidate.dimension_provider import (
    CandidateDimensionProvider,
)


class CandidateDimensionProviderRegistry:
    def __init__(self) -> None:
        self._providers: dict[
            type[CandidateDimensionProvider],
            CandidateDimensionProvider,
        ] = {}

    def register(
        self,
        provider: CandidateDimensionProvider,
    ) -> None:
        if not isinstance(
            provider,
            CandidateDimensionProvider,
        ):
            raise TypeError(
                "provider must be a CandidateDimensionProvider"
            )

        provider_type = type(provider)

        if provider_type in self._providers:
            raise ValueError(
                "Candidate dimension provider already registered: "
                f"{provider_type.__name__}"
            )

        existing_dimensions = set(
            self.get_dimensions()
        )
        provider_dimensions = provider.get_dimensions()

        duplicate_dimensions = (
            existing_dimensions
            & set(provider_dimensions)
        )

        if duplicate_dimensions:
            duplicate_name = sorted(
                duplicate_dimensions
            )[0]
            raise ValueError(
                "Candidate dimension already registered: "
                f"{duplicate_name}"
            )

        self._providers[provider_type] = provider

    def get_dimensions(
        self,
    ) -> dict[str, list[Any]]:
        dimensions: dict[str, list[Any]] = {}

        for provider in self._providers.values():
            for name, values in (
                provider.get_dimensions().items()
            ):
                dimensions[name] = list(values)

        return dimensions
