from __future__ import annotations

from src.research.signals.base import SignalGenerator


class SignalGeneratorRegistry:
    """
    Registry for signal generators.
    """

    def __init__(self) -> None:
        self._generators: dict[str, type[SignalGenerator]] = {}

    def register(self, generator_cls: type[SignalGenerator]) -> None:
        name = generator_cls.name

        if name in self._generators:
            raise ValueError(f"Signal generator already registered: {name}")

        self._generators[name] = generator_cls

    def get(self, name: str) -> type[SignalGenerator]:
        if name not in self._generators:
            raise KeyError(f"Signal generator not found: {name}")

        return self._generators[name]

    def names(self) -> list[str]:
        return sorted(self._generators.keys())
