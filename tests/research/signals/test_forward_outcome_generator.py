import pandas as pd
import pytest

from src.research.signals import (
    ForwardOutcome,
    ForwardOutcomeGenerator,
    SignalEvent,
)


class ExampleForwardOutcomeGenerator(ForwardOutcomeGenerator):
    name = "example_forward_return"

    def generate(
        self,
        df: pd.DataFrame,
        events: list[SignalEvent],
    ) -> list[ForwardOutcome]:
        return [
            ForwardOutcome(
                timestamp=event.timestamp,
                value=0.01,
                horizon=1,
                metadata={"source": self.name},
            )
            for event in events
        ]


def test_forward_outcome_generator_can_generate_outcomes() -> None:
    timestamp = pd.Timestamp("2024-01-01 10:00:00")

    df = pd.DataFrame(
        {"close": [100.0, 101.0]},
        index=pd.to_datetime(
            [
                "2024-01-01 10:00:00",
                "2024-01-01 11:00:00",
            ]
        ),
    )

    events = [
        SignalEvent(
            timestamp=timestamp,
            signal_name="example",
            direction=1,
        )
    ]

    generator = ExampleForwardOutcomeGenerator()
    outcomes = generator.generate(df=df, events=events)

    assert len(outcomes) == 1
    assert outcomes[0].timestamp == timestamp
    assert outcomes[0].value == 0.01
    assert outcomes[0].horizon == 1
    assert outcomes[0].metadata == {"source": "example_forward_return"}


def test_forward_outcome_generator_base_is_abstract() -> None:
    with pytest.raises(TypeError):
        ForwardOutcomeGenerator()
