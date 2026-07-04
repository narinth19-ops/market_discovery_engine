from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping, Sequence, Any


@dataclass
class CandidateDimensionRegistry:
    dimensions: dict[str, Sequence[Any]] = field(default_factory=dict)

    def register(self, name: str, values: Sequence[Any]) -> None:
        if not name:
            raise ValueError("Dimension name must not be empty")

        if not values:
            raise ValueError("Dimension values must not be empty")

        self.dimensions[name] = values

    def get_dimensions(self) -> Mapping[str, Sequence[Any]]:
        return dict(self.dimensions)
