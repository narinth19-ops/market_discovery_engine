from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Mapping


@dataclass(frozen=True)
class CandidateDimension:
    name: str
    values: list[Any]


class CandidateDimensionProvider(ABC):
    @abstractmethod
    def get_dimensions(self) -> dict[str, list[Any]]:
        raise NotImplementedError


class StaticCandidateDimensionProvider(CandidateDimensionProvider):
    def __init__(self, dimensions: Mapping[str, list[Any]]) -> None:
        self.dimensions = {
            name: list(values)
            for name, values in dimensions.items()
        }

    def get_dimensions(self) -> dict[str, list[Any]]:
        return {
            name: list(values)
            for name, values in self.dimensions.items()
        }
