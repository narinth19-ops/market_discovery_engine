from src.research.reporting.validated_edge_report import (
    ValidatedEdgeReport,
)
from src.research.scoring.validated_edge_result import (
    ValidatedEdgeResult,
)


class ValidatedEdgeReportBuilder:

    def build(
        self,
        results: list[ValidatedEdgeResult],
    ) -> ValidatedEdgeReport:
        return ValidatedEdgeReport(
            results=results,
        )
