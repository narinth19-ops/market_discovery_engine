from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.research.reporting.expanded_filter_loader import (
    deserialize_expanded_filter,
)


class ExpansionCandidateDataset:
    REQUIRED_COLUMNS = (
        "candidate",
        "expanded_filter",
    )

    @classmethod
    def read(
        cls,
        path: str | Path,
    ) -> pd.DataFrame:
        resolved_path = Path(path)

        if not resolved_path.exists():
            raise FileNotFoundError(
                "Expansion candidate file does not exist: "
                f"{resolved_path}"
            )

        if not resolved_path.is_file():
            raise ValueError(
                "Expansion candidate path must be a file: "
                f"{resolved_path}"
            )

        frame = pd.read_csv(
            resolved_path
        )

        missing = sorted(
            set(cls.REQUIRED_COLUMNS)
            - set(frame.columns)
        )

        if missing:
            raise ValueError(
                "Missing required expansion candidate columns: "
                f"{missing}"
            )

        frame["expanded_filter"] = (
            frame["expanded_filter"].map(
                deserialize_expanded_filter
            )
        )

        return frame
