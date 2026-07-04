from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping


@dataclass(frozen=True)
class CandidateDimension:
    name: str
    values: list[Any]


class StaticCandidateDimensionProvider:
    def __init__(self, dimensions: Mapping[str, list[Any]]) -> None:
        self.dimensions = dict(dimensions)

    def get_dimensions(self) -> dict[str, list[Any]]:
        return {
            name: list(values)
            for name, values in self.dimensions.items()
        }
