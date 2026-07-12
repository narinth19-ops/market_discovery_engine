from __future__ import annotations

from ast import literal_eval
from collections.abc import Callable, Iterable
from pathlib import Path
import sys

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(
        0,
        str(PROJECT_ROOT),
    )


from scripts.run_candidate_discovery import (  # noqa: E402
    CACHE_DIR,
)
from src.research.candidate.walk_forward_expansion_adapter import (  # noqa: E402
    WalkForwardExpansionAdapter,
)
from src.research.observations.repository import (  # noqa: E402
    ObservationCacheRepository,
)


ObservationSource = (
    dict[int, pd.DataFrame]
    | Iterable[tuple[int, pd.DataFrame]]
    | Callable[
        [],
        Iterable[tuple[int, pd.DataFrame]],
    ]
)


OBSERVATION_COLUMNS = (
    "timestamp",
    "outcome_value",
    "atr",
    "session",
    "weekday",
    "atr_regime",
    "breakout_strength_bucket",
    "pdh_distance_bucket",
    "pdl_distance_bucket",
)


DEFAULT_INPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "candidate_expansion.csv"
)

DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "candidate_expansion_walk_forward.csv"
)


def deserialize_expanded_filter(
    value: object,
) -> object:
    if not isinstance(value, str):
        return value

    parsed = literal_eval(value)

    if not isinstance(parsed, dict):
        raise ValueError(
            "expanded_filter must deserialize to a dict"
        )

    return parsed


def run(
    *,
    input_path: str | Path = DEFAULT_INPUT_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
    observations_by_year: ObservationSource | None = None,
) -> pd.DataFrame:
    resolved_input = Path(input_path)
    resolved_output = Path(output_path)

    if not resolved_input.exists():
        raise FileNotFoundError(
            f"Input file does not exist: {resolved_input}"
        )

    if not resolved_input.is_file():
        raise ValueError(
            f"Input path must be a file: {resolved_input}"
        )

    if observations_by_year is None:
        repository = ObservationCacheRepository(
            CACHE_DIR,
            columns=OBSERVATION_COLUMNS,
        )
        observations_by_year = repository.iter_years

    candidates = pd.read_csv(
        resolved_input
    )

    if "expanded_filter" in candidates.columns:
        candidates["expanded_filter"] = (
            candidates["expanded_filter"].map(
                deserialize_expanded_filter
            )
        )

    adapter = WalkForwardExpansionAdapter()

    result = adapter.run(
        candidates=candidates,
        observations_by_year=observations_by_year,
    )

    resolved_output.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    result.to_csv(
        resolved_output,
        index=False,
    )

    return result


def main() -> None:
    run()


if __name__ == "__main__":
    main()
