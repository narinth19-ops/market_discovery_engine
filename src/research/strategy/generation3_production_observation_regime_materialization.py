"""Prior-only production materialization for frozen G3 regime predicates.

This pure transformation boundary does not evaluate or publish results.  It
reuses the existing walk-forward quantile state and treats 2015 solely as
calibration state for the 2016-2025 production observations.
"""

from __future__ import annotations

from datetime import datetime
from typing import Mapping, Sequence

import pandas as pd

from src.research.walk_forward.quantile_state import WalkForwardQuantileState


_REGIMES = (
    (
        "range_compression_ratio_20",
        "range_compression_regime",
        ("compressed", "normal", "expanded"),
    ),
    (
        "parkinson_volatility_20",
        "parkinson_volatility_regime",
        ("low", "normal", "high"),
    ),
)


def _year(row: Mapping[str, object]) -> int:
    timestamp = row.get("timestamp")
    if not isinstance(timestamp, datetime):
        raise RuntimeError("Generation-3 observation timestamp is not datetime")
    return timestamp.year


def materialize_generation3_production_observation_regimes(
    *,
    calibration_rows: Sequence[Mapping[str, object]],
    runtime_rows: Sequence[Mapping[str, object]],
) -> tuple[dict[str, object], ...]:
    """Materialize 2016-2025 regimes from strictly prior annual state."""
    if not calibration_rows or any(_year(row) != 2015 for row in calibration_rows):
        raise RuntimeError(
            "Generation-3 regime calibration must contain 2015 rows only"
        )

    runtime_by_year: dict[int, list[Mapping[str, object]]] = {
        year: [] for year in range(2016, 2026)
    }
    for row in runtime_rows:
        year = _year(row)
        if year not in runtime_by_year:
            raise RuntimeError(
                "Generation-3 regime runtime rows must be from 2016-2025"
            )
        runtime_by_year[year].append(row)

    states = {
        source: WalkForwardQuantileState(
            source_column=source,
            output_column=output,
            quantiles=(1 / 3, 2 / 3),
            labels=labels,
        )
        for source, output, labels in _REGIMES
    }
    history = {
        source: pd.Series(
            [row.get(source) for row in calibration_rows],
            dtype=float,
        ).dropna().tolist()
        for source, _, _ in _REGIMES
    }

    transformed_rows: list[dict[str, object]] = []

    for year in range(2016, 2026):
        year_rows = runtime_by_year[year]
        if not year_rows:
            continue

        frame = pd.DataFrame(year_rows)

        for source, _, _ in _REGIMES:
            if source not in frame.columns:
                raise RuntimeError(
                    f"Generation-3 observation input missing {source}"
                )
            states[source].fit(pd.Series(history[source], dtype=float))
            frame = states[source].transform(frame)

        transformed_rows.extend(frame.to_dict(orient="records"))

        # Update only after every current-year row has been transformed.
        for source, _, _ in _REGIMES:
            history[source].extend(frame[source].dropna().tolist())

    return tuple(transformed_rows)
