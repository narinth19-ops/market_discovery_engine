from __future__ import annotations

import ast
from typing import Any

import pandas as pd


class WalkForwardExpansionAdapter:
    def __init__(self, walk_forward: Any) -> None:
        self.walk_forward = walk_forward

    def run(
        self,
        candidates: pd.DataFrame,
    ) -> pd.DataFrame:
        results: list[pd.DataFrame] = []

        for _, candidate_row in candidates.iterrows():
            candidate_name = candidate_row["candidate"]
            expanded_filter = candidate_row["expanded_filter"]

            if isinstance(expanded_filter, str):
                expanded_filter = ast.literal_eval(expanded_filter)

            walk_forward_result = self.walk_forward.run(
                expanded_filter,
            ).copy()

            if "candidate" in walk_forward_result.columns:
                walk_forward_result["candidate"] = candidate_name
            else:
                walk_forward_result.insert(
                    0,
                    "candidate",
                    candidate_name,
                )

            results.append(walk_forward_result)

        if not results:
            return pd.DataFrame()

        return pd.concat(
            results,
            ignore_index=True,
        )
