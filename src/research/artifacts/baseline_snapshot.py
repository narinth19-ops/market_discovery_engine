from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class BaselineSnapshot:

    dataset: str
    coverage: str
    validated_edge_count: int
    market_property_count: int
    quality_status: str
    git_commit: str

    def to_dict(self) -> dict[str, object]:
        return asdict(self)
