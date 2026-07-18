from __future__ import annotations

import pandas as pd


class CandidateForwardReporter:
    def build(
        self,
        results: pd.DataFrame,
        *,
        forward_years: set[int],
    ) -> pd.DataFrame:
        required = {
            "candidate",
            "test_year",
        }

        missing = (
            required
            - set(results.columns)
        )

        if missing:
            raise ValueError(
                f"Missing required forward report columns: {sorted(missing)}"
            )

        return results[
            results["test_year"].isin(
                forward_years
            )
        ].copy()
