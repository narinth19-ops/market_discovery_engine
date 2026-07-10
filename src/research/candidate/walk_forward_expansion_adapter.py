from __future__ import annotations

from typing import Protocol

import pandas as pd


class CandidateWalkForward(Protocol):
    def run(
        self,
        candidate: str,
    ) -> pd.DataFrame:
        ...


class WalkForwardExpansionAdapter:
    REQUIRED_COLUMNS = {
        "candidate",
    }

    def __init__(
        self,
        walk_forward: CandidateWalkForward,
    ) -> None:
        self.walk_forward = walk_forward

    def run(
        self,
        candidates: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_candidates(candidates)

        if candidates.empty:
            return pd.DataFrame()

        results: list[pd.DataFrame] = []

        for candidate in candidates["candidate"]:
            result = self.walk_forward.run(
                str(candidate)
            )

            results.append(result)

        if not results:
            return pd.DataFrame()

        return pd.concat(
            results,
            ignore_index=True,
        )

    def _validate_candidates(
        self,
        candidates: pd.DataFrame,
    ) -> None:
        missing = (
            self.REQUIRED_COLUMNS
            - set(candidates.columns)
        )

        if missing:
            raise ValueError(
                "candidates is missing required columns: "
                f"{sorted(missing)}"
            )
