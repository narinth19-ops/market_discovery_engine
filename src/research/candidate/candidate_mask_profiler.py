from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import contextmanager
from time import perf_counter


class CandidateMaskProfiler:
    def __init__(
        self,
        *,
        clock: Callable[[], float] = perf_counter,
    ) -> None:
        self._clock = clock
        self._timings: dict[str, float] = {}

    @contextmanager
    def measure(
        self,
        label: str,
    ) -> Iterator[None]:
        started_at = self._clock()

        try:
            yield
        finally:
            elapsed = self._clock() - started_at
            self._timings[label] = (
                self._timings.get(label, 0.0) + elapsed
            )

    def timings(self) -> dict[str, float]:
        return dict(self._timings)
