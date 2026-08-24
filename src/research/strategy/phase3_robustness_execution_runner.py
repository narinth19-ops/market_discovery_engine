"""Frozen execution runner boundary for Phase-3 robustness."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Phase3RobustnessExecutionRunner:
    """
    Authority-only execution runner.

    This boundary intentionally does not:
    - calculate robustness metrics
    - mutate artifacts
    - write filesystem state
    - produce result-bearing facts

    It only represents the execution admission boundary.
    """

    execution_boundary_identity: str

    def execute(self) -> str:
        return self.execution_boundary_identity
