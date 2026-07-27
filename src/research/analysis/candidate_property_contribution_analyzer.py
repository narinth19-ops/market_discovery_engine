from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from math import fsum
from typing import Literal

import numpy as np
import pandas as pd

from src.research.analysis.candidate_parent_lattice_builder import (
    CandidateParentEdge,
)
from src.research.statistics.bootstrap import (
    BootstrapConfidenceIntervalMethod,
)
from src.research.statistics.exact_paired_sign_flip import (
    ExactPairedSignFlipTest,
)


EvidenceStatus = Literal["Supported", "Unsupported"]
DescriptiveDirection = Literal[
    "positive",
    "negative",
    "zero",
]


@dataclass(frozen=True)
class CandidatePropertyContributionFold:
    test_year: int
    child_mean_r: float
    parent_mean_r: float
    delta: float


@dataclass(frozen=True)
class CandidatePropertyContributionResult:
    child_candidate: str
    child_depth: int
    removed_property_name: str
    removed_property_value: str
    parent_candidate: str
    parent_depth: int
    evidence_status: EvidenceStatus
    unsupported_reason: str | None
    fold_count: int | None
    mean_delta: float | None
    median_delta: float | None
    std_delta: float | None
    min_delta: float | None
    max_delta: float | None
    positive_fold_count: int | None
    negative_fold_count: int | None
    zero_fold_count: int | None
    positive_fold_ratio: float | None
    descriptive_direction: DescriptiveDirection | None
    sign_flip_p_value: float | None
    sign_flip_permutation_count: int | None
    bootstrap_ci_lower: float | None
    bootstrap_ci_upper: float | None
    folds: tuple[CandidatePropertyContributionFold, ...]


class CandidatePropertyContributionAnalyzer:
    SCHEDULED_TEST_YEARS = tuple(
        range(2016, 2027)
    )
    BOOTSTRAP_RESAMPLES = 1000
    BOOTSTRAP_CONFIDENCE_LEVEL = 0.95

    CHILD_REQUIRED_COLUMNS = {
        "candidate",
        "test_year",
        "mean_r",
    }
    PARENT_REQUIRED_COLUMNS = {
        "parent_candidate",
        "test_year",
        "mean_r",
    }

    def analyze(
        self,
        *,
        edge: CandidateParentEdge,
        child_folds: pd.DataFrame,
        parent_folds: pd.DataFrame,
    ) -> CandidatePropertyContributionResult:
        self._validate_columns(
            frame=child_folds,
            required=self.CHILD_REQUIRED_COLUMNS,
            frame_name="child fold evidence",
        )
        self._validate_columns(
            frame=parent_folds,
            required=self.PARENT_REQUIRED_COLUMNS,
            frame_name="parent fold evidence",
        )

        child = self._select_edge_folds(
            frame=child_folds,
            identity_column="candidate",
            identity=edge.child_candidate,
        )
        parent = self._select_edge_folds(
            frame=parent_folds,
            identity_column="parent_candidate",
            identity=edge.parent_candidate,
        )

        unsupported_reason = self._unsupported_reason(
            child=child,
            parent=parent,
        )
        if unsupported_reason is not None:
            return self._unsupported_result(
                edge=edge,
                reason=unsupported_reason,
            )

        aligned = child.merge(
            parent,
            on="test_year",
            how="inner",
            validate="one_to_one",
            suffixes=("_child", "_parent"),
            sort=True,
        ).sort_values(
            "test_year",
            kind="stable",
        )

        deltas = [
            float(child_mean_r)
            - float(parent_mean_r)
            for child_mean_r, parent_mean_r in zip(
                aligned["mean_r_child"],
                aligned["mean_r_parent"],
                strict=True,
            )
        ]
        mean_delta = fsum(deltas) / len(deltas)
        sign_flip = ExactPairedSignFlipTest().compute(
            deltas
        )
        bootstrap = BootstrapConfidenceIntervalMethod(
            confidence_level=(
                self.BOOTSTRAP_CONFIDENCE_LEVEL
            ),
            n_resamples=self.BOOTSTRAP_RESAMPLES,
            random_seed=self._bootstrap_seed(edge),
        ).run(
            pd.Series(deltas, dtype=float)
        )

        positive_count = sum(
            delta > 0.0
            for delta in deltas
        )
        negative_count = sum(
            delta < 0.0
            for delta in deltas
        )
        zero_count = len(deltas) - (
            positive_count + negative_count
        )

        return CandidatePropertyContributionResult(
            **asdict(edge),
            evidence_status="Supported",
            unsupported_reason=None,
            fold_count=len(deltas),
            mean_delta=mean_delta,
            median_delta=float(np.median(deltas)),
            std_delta=float(np.std(deltas, ddof=0)),
            min_delta=min(deltas),
            max_delta=max(deltas),
            positive_fold_count=positive_count,
            negative_fold_count=negative_count,
            zero_fold_count=zero_count,
            positive_fold_ratio=(
                positive_count / len(deltas)
            ),
            descriptive_direction=(
                self._direction(mean_delta)
            ),
            sign_flip_p_value=sign_flip.p_value,
            sign_flip_permutation_count=(
                sign_flip.permutation_count
            ),
            bootstrap_ci_lower=bootstrap[
                "bootstrap_ci_lower"
            ],
            bootstrap_ci_upper=bootstrap[
                "bootstrap_ci_upper"
            ],
            folds=tuple(
                CandidatePropertyContributionFold(
                    test_year=int(row.test_year),
                    child_mean_r=float(
                        row.mean_r_child
                    ),
                    parent_mean_r=float(
                        row.mean_r_parent
                    ),
                    delta=delta,
                )
                for row, delta in zip(
                    aligned.itertuples(index=False),
                    deltas,
                    strict=True,
                )
            ),
        )

    @staticmethod
    def _validate_columns(
        *,
        frame: pd.DataFrame,
        required: set[str],
        frame_name: str,
    ) -> None:
        missing = required - set(frame.columns)
        if missing:
            raise ValueError(
                f"{frame_name} is missing columns: "
                f"{sorted(missing)}"
            )

    @classmethod
    def _select_edge_folds(
        cls,
        *,
        frame: pd.DataFrame,
        identity_column: str,
        identity: str,
    ) -> pd.DataFrame:
        selected = frame.loc[
            frame[identity_column].eq(identity),
            ["test_year", "mean_r"],
        ].copy()
        selected["test_year"] = pd.to_numeric(
            selected["test_year"],
            errors="coerce",
        )
        selected["mean_r"] = pd.to_numeric(
            selected["mean_r"],
            errors="coerce",
        )
        return selected

    @classmethod
    def _unsupported_reason(
        cls,
        *,
        child: pd.DataFrame,
        parent: pd.DataFrame,
    ) -> str | None:
        if (
            child["test_year"].duplicated().any()
            or parent["test_year"].duplicated().any()
        ):
            return "duplicate_fold"

        expected_years = set(
            cls.SCHEDULED_TEST_YEARS
        )
        child_years = set(child["test_year"])
        parent_years = set(parent["test_year"])
        if (
            child_years != expected_years
            or parent_years != expected_years
        ):
            return "incomplete_fold_evidence"

        if (
            not np.isfinite(
                child["mean_r"].to_numpy(dtype=float)
            ).all()
            or not np.isfinite(
                parent["mean_r"].to_numpy(dtype=float)
            ).all()
        ):
            return "nonfinite_fold_evidence"

        return None

    @staticmethod
    def _bootstrap_seed(
        edge: CandidateParentEdge,
    ) -> int:
        identity = json.dumps(
            asdict(edge),
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
        digest = hashlib.sha256(identity).digest()
        return int.from_bytes(
            digest[:8],
            byteorder="big",
            signed=False,
        )

    @staticmethod
    def _direction(
        mean_delta: float,
    ) -> DescriptiveDirection:
        if mean_delta > 0.0:
            return "positive"
        if mean_delta < 0.0:
            return "negative"
        return "zero"

    @staticmethod
    def _unsupported_result(
        *,
        edge: CandidateParentEdge,
        reason: str,
    ) -> CandidatePropertyContributionResult:
        return CandidatePropertyContributionResult(
            **asdict(edge),
            evidence_status="Unsupported",
            unsupported_reason=reason,
            fold_count=None,
            mean_delta=None,
            median_delta=None,
            std_delta=None,
            min_delta=None,
            max_delta=None,
            positive_fold_count=None,
            negative_fold_count=None,
            zero_fold_count=None,
            positive_fold_ratio=None,
            descriptive_direction=None,
            sign_flip_p_value=None,
            sign_flip_permutation_count=None,
            bootstrap_ci_lower=None,
            bootstrap_ci_upper=None,
            folds=(),
        )
