from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable

from src.research.signals.models import SignalObservation


class SignalFilter(ABC):
    name = "base"

    @abstractmethod
    def matches(
        self,
        observation: SignalObservation,
    ) -> bool:
        raise NotImplementedError

    def filter(
        self,
        observations: Iterable[SignalObservation],
    ) -> list[SignalObservation]:
        return [
            observation
            for observation in observations
            if self.matches(observation)
        ]
