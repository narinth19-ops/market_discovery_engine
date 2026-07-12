from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FilterValue:
    dimension: str
    value: str

    def __post_init__(self) -> None:
        if not self.dimension:
            raise ValueError(
                "dimension must not be empty"
            )

        if not self.value:
            raise ValueError(
                "value must not be empty"
            )
