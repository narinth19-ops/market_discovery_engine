from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd


@dataclass(frozen=True)
class SignalEvent:
    """
    A single signal occurrence detected from market data.

    This is intentionally generic so it can represent breakout,
    volatility expansion, compression, opening range breakout,
    liquidity sweep, or triple-barrier entry events.
    """

    timestamp: pd.Timestamp
    signal_name: str
    direction: int
    metadata: dict[str, Any] | None = None

    def __post_init__(self) -> None:
        if self.direction not in {-1, 0, 1}:
            raise ValueError("direction must be one of -1, 0, or 1")


@dataclass(frozen=True)
class ForwardOutcome:
    """
    Forward-looking outcome after a signal event.

    value can represent forward return, R-multiple,
    max favorable excursion, max adverse excursion,
    or any future metric used for statistical testing.
    """

    timestamp: pd.Timestamp
    value: float
    horizon: int
    metadata: dict[str, Any] | None = None

    def __post_init__(self) -> None:
        if self.horizon <= 0:
            raise ValueError("horizon must be positive")


@dataclass(frozen=True)
class SignalObservation:
    """
    A joined signal event and its forward outcome.
    """

    event: SignalEvent
    outcome: ForwardOutcome

    def __post_init__(self) -> None:
        if self.event.timestamp != self.outcome.timestamp:
            raise ValueError("event and outcome timestamps must match")
