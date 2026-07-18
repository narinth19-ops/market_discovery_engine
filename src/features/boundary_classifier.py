from __future__ import annotations


class BoundaryClassifier:
    def __init__(
        self,
        boundaries: tuple[float, ...],
    ) -> None:
        if not boundaries:
            raise ValueError(
                "boundaries must not be empty"
            )

        if any(
            left >= right
            for left, right in zip(
                boundaries,
                boundaries[1:],
            )
        ):
            raise ValueError(
                "boundaries must be strictly increasing"
            )

        self.boundaries = boundaries

    def classify(
        self,
        value: float,
    ) -> str:
        if value <= self.boundaries[0]:
            return "low"

        if value >= self.boundaries[-1]:
            return "high"

        return "mid"
