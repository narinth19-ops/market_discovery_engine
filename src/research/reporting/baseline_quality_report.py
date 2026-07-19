from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class BaselineQualityReport:

    validated_edge_count: int
    market_property_count: int
    stability_available: bool
    readiness_passed: bool
    passed: bool

    def to_markdown(self) -> str:
        status = (
            "ACCEPTED"
            if self.passed
            else "REJECTED"
        )

        return f"""# Baseline Quality Report

Validated edges:
{self.validated_edge_count}

Market properties:
{self.market_property_count}

Stability:
{"PASS" if self.stability_available else "FAIL"}

Readiness:
{"PASS" if self.readiness_passed else "FAIL"}

Status:
{status}
"""
