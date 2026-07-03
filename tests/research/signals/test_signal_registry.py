import pandas as pd
import pytest

from src.research.signals import (
    SignalEvent,
    SignalGenerator,
    SignalGeneratorRegistry,
)


class ExampleSignalGenerator(SignalGenerator):
    name = "example"

    def generate(self, df: pd.DataFrame) -> list[SignalEvent]:
        return []


class AnotherSignalGenerator(SignalGenerator):
    name = "another"

    def generate(self, df: pd.DataFrame) -> list[SignalEvent]:
        return []


def test_signal_generator_registry_can_register_and_get_generator() -> None:
    registry = SignalGeneratorRegistry()

    registry.register(ExampleSignalGenerator)

    assert registry.get("example") is ExampleSignalGenerator


def test_signal_generator_registry_returns_sorted_names() -> None:
    registry = SignalGeneratorRegistry()

    registry.register(ExampleSignalGenerator)
    registry.register(AnotherSignalGenerator)

    assert registry.names() == ["another", "example"]


def test_signal_generator_registry_rejects_duplicate_names() -> None:
    registry = SignalGeneratorRegistry()

    registry.register(ExampleSignalGenerator)

    with pytest.raises(ValueError, match="already registered"):
        registry.register(ExampleSignalGenerator)


def test_signal_generator_registry_raises_for_missing_name() -> None:
    registry = SignalGeneratorRegistry()

    with pytest.raises(KeyError, match="not found"):
        registry.get("missing")
