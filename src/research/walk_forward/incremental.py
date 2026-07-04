from __future__ import annotations

from pathlib import Path

import pandas as pd


class IncrementalWalkForward:

    def __init__(self):
        self.rows = []

    def process_year(
        self,
        year: int,
        observations: pd.DataFrame,
    ) -> None:
        """
        Process one year of observations.

        This function should update internal statistics only.
        """

        raise NotImplementedError

    def finalize(self) -> pd.DataFrame:
        """
        Return final summary dataframe.
        """

        return pd.DataFrame(self.rows)
