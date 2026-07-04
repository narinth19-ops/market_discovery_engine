from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from typing import Iterable, Mapping, Sequence, Any


@dataclass(frozen=True)
class Candidate:
    name: str
    filters: Mapping[str, Any]


class CandidateGenerator:
    """
    Generate research candidates from feature dimensions.

    Example:
        session x weekday
        atr_regime x session
        session x weekday x atr_regime
    """

    def generate(
        self,
        dimensions: Mapping[str, Sequence[Any]],
        include_single_dimension: bool = False,
        max_depth: int | None = None,
    ) -> list[Candidate]:
        if not dimensions:
            return []

        keys = list(dimensions.keys())

        if max_depth is None:
            max_depth = len(keys)

        candidates: list[Candidate] = []

        min_depth = 1 if include_single_dimension else 2

        for depth in range(min_depth, max_depth + 1):
            for selected_keys in self._combinations(keys, depth):
                value_sets = [dimensions[key] for key in selected_keys]

                for values in product(*value_sets):
                    filters = dict(zip(selected_keys, values))
                    name = self._build_name(filters)
                    candidates.append(Candidate(name=name, filters=filters))

        return candidates

    def _build_name(self, filters: Mapping[str, Any]) -> str:
        return "__".join(f"{key}={value}" for key, value in filters.items())

    def _combinations(self, items: Sequence[str], depth: int) -> Iterable[tuple[str, ...]]:
        if depth == 0:
            yield tuple()
            return

        if depth > len(items):
            return

        def backtrack(start: int, path: list[str]) -> Iterable[tuple[str, ...]]:
            if len(path) == depth:
                yield tuple(path)
                return

            for i in range(start, len(items)):
                path.append(items[i])
                yield from backtrack(i + 1, path)
                path.pop()

        yield from backtrack(0, [])
