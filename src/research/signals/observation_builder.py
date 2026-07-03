from __future__ import annotations

from src.research.signals.models import (
    ForwardOutcome,
    SignalEvent,
    SignalObservation,
)


class SignalObservationBuilder:
    """
    Builds signal observations by joining signal events with forward outcomes.

    Events and outcomes are matched by timestamp.
    """

    def build(
        self,
        events: list[SignalEvent],
        outcomes: list[ForwardOutcome],
    ) -> list[SignalObservation]:
        outcomes_by_timestamp = {outcome.timestamp: outcome for outcome in outcomes}

        observations: list[SignalObservation] = []

        for event in events:
            outcome = outcomes_by_timestamp.get(event.timestamp)

            if outcome is None:
                continue

            observations.append(
                SignalObservation(
                    event=event,
                    outcome=outcome,
                )
            )

        return observations
