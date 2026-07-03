import pandas as pd
import pytest

from src.research.signals import SignalEvent, SignalGenerator


class ExampleSignalGenerator(SignalGenerator):
    name = "example"

    def generate(self, df: pd.DataFrame) -> list[SignalEvent]:
        return [
            SignalEvent(
                timestamp=df.index[0],
                signal_name=self.name,
                direction=1,
            )
        ]


def test_signal_generator_can_generate_events() -> None:
    df = pd.DataFrame(
        {"close": [100.0, 101.0]},
        index=pd.to_datetime(["2024-01-01", "2024-01-02"]),
    )

    generator = ExampleSignalGenerator()
    events = generator.generate(df)

    assert len(events) == 1
    assert events[0].signal_name == "example"
    assert events[0].direction == 1


def test_signal_generator_base_is_abstract() -> None:
    with pytest.raises(TypeError):
        SignalGenerator()
