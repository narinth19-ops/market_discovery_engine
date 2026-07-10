from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

import pandas as pd


class StabilityAnalyzer(Protocol):
    def analyze(
        self,
        df: pd.DataFrame,
    ) -> pd.DataFrame:
        ...


@dataclass(frozen=True)
class CandidateStabilityReport:
    """
    Generate a candidate stability CSV report.

    File I/O is kept separate from candidate stability analysis.
    """

    analyzer: StabilityAnalyzer

    def generate(
        self,
        *,
        input_path: str | Path,
        output_path: str | Path,
    ) -> pd.DataFrame:
        resolved_input = Path(input_path)
        resolved_output = Path(output_path)

        self._validate_input_path(
            resolved_input
        )

        source = pd.read_csv(
            resolved_input
        )

        result = self.analyzer.analyze(
            source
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

    def _validate_input_path(
        self,
        input_path: Path,
    ) -> None:
        if not input_path.exists():
            raise FileNotFoundError(
                f"Input file does not exist: {input_path}"
            )

        if not input_path.is_file():
            raise ValueError(
                f"Input path must be a file: {input_path}"
            )
