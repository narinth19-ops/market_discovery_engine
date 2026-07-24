from __future__ import annotations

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
from src.research.candidate.refinement_frontier_filter import (  # noqa: E402
    RefinementFrontierFilter,
)
from src.research.observations.repository import (  # noqa: E402
    ObservationCacheRepository,
)
from src.research.observations.schema import (  # noqa: E402
    EXPANSION_WALK_FORWARD_OBSERVATION_COLUMNS,
)
from src.research.reporting.expansion_candidate_dataset import (  # noqa: E402
    ExpansionCandidateDataset,
)
from src.research.reporting.interaction_expander import (  # noqa: E402
    InteractionExpander,
)


ObservationSource = (
    dict[int, pd.DataFrame]
    | Iterable[tuple[int, pd.DataFrame]]
    | Callable[
        [],
        Iterable[tuple[int, pd.DataFrame]],
    ]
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


def _include_base_candidates(
    candidates: pd.DataFrame,
) -> pd.DataFrame:
    if "base_candidate" not in candidates.columns:
        return candidates

    base_rows = candidates.copy()

    base_rows["candidate"] = (
        base_rows["base_candidate"]
    )

    base_rows["expanded_filter"] = (
        base_rows["base_candidate"].map(
            InteractionExpander.parse_candidate
        )
    )

    result = pd.concat(
        [
            candidates,
            base_rows[
                candidates.columns
            ],
        ],
        ignore_index=True,
    )

    return (
        result.drop_duplicates(
            subset=["candidate"],
            keep="first",
        )
        .reset_index(drop=True)
    )


def run(
    *,
    input_path: str | Path = DEFAULT_INPUT_PATH,
    frontier_path: str | Path | None = None,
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
            columns=EXPANSION_WALK_FORWARD_OBSERVATION_COLUMNS,
        )
        observations_by_year = repository.iter_years

    candidates = ExpansionCandidateDataset.read(
        resolved_input
    )

    if frontier_path is not None:
        frontier = pd.read_csv(
            frontier_path
        )

        candidates = RefinementFrontierFilter().apply(
            expansions=candidates,
            frontier=frontier,
        )

    if frontier_path is None:
        candidates = _include_base_candidates(
            candidates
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
