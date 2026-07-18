from __future__ import annotations

import json
from dataclasses import (
    asdict,
    dataclass,
)
from pathlib import Path


@dataclass(frozen=True)
class FeatureBoundaryArtifact:
    feature_name: str
    quantiles: tuple[float, ...]
    boundaries: tuple[float, ...]
    training_years: tuple[int, ...]


class BoundaryStore:
    def save(
        self,
        artifact: FeatureBoundaryArtifact,
        path: Path,
    ) -> None:
        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        data = asdict(artifact)

        data["quantiles"] = list(
            artifact.quantiles
        )
        data["boundaries"] = list(
            artifact.boundaries
        )
        data["training_years"] = list(
            artifact.training_years
        )

        path.write_text(
            json.dumps(
                data,
                indent=2,
            )
        )

    def load(
        self,
        path: Path,
    ) -> FeatureBoundaryArtifact:
        if not path.exists():
            raise FileNotFoundError(path)

        data = json.loads(
            path.read_text()
        )

        return FeatureBoundaryArtifact(
            feature_name=data["feature_name"],
            quantiles=tuple(
                float(value)
                for value in data["quantiles"]
            ),
            boundaries=tuple(
                float(value)
                for value in data["boundaries"]
            ),
            training_years=tuple(
                int(value)
                for value in data["training_years"]
            ),
        )
