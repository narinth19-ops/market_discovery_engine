from __future__ import annotations

from src.research.artifacts.baseline_snapshot import (
    BaselineSnapshot,
)


class BaselineSnapshotBuilder:

    def build(
        self,
        *,
        dataset: str,
        coverage: str,
        validated_edge_count: int,
        market_property_count: int,
        quality_status: str,
        git_commit: str,
    ) -> BaselineSnapshot:

        return BaselineSnapshot(
            dataset=dataset,
            coverage=coverage,
            validated_edge_count=(
                validated_edge_count
            ),
            market_property_count=(
                market_property_count
            ),
            quality_status=quality_status,
            git_commit=git_commit,
        )
