from pathlib import Path
from typing import Protocol

import pandas as pd


class ValidatedEdgeReportLike(Protocol):
    def to_frame(self) -> pd.DataFrame:
        ...


class ValidatedEdgeReportExporter:
    def export(
        self,
        report: ValidatedEdgeReportLike,
        output_path: Path,
    ) -> None:
        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        report.to_frame().to_csv(
            output_path,
            index=False,
        )
