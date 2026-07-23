from __future__ import annotations

from collections.abc import Mapping
from typing import Any


class PatternIdentityNormalizer:
    def __init__(
        self,
        *,
        base_filters: Mapping[str, Any] | None = None,
    ) -> None:
        self._base_components = frozenset(
            f"{dimension}={value}"
            for dimension, value in (
                base_filters or {}
            ).items()
        )

    def normalize(
        self,
        pattern: object,
    ) -> str | None:
        components = self.parse(
            pattern
        )

        normalized_components = tuple(
            component
            for component in components
            if component not in self._base_components
        )

        if not normalized_components:
            return None

        return "__".join(
            normalized_components
        )

    @staticmethod
    def parse(
        pattern: object,
    ) -> tuple[str, ...]:
        if not isinstance(pattern, str):
            raise ValueError(
                "pattern values must be strings"
            )

        components = tuple(
            sorted(
                {
                    component.strip()
                    for component in pattern.split(
                        "__"
                    )
                    if component.strip()
                }
            )
        )

        if not components:
            raise ValueError(
                "pattern values must not be empty"
            )

        return components
