from __future__ import annotations

import hashlib
import struct

import numpy as np
import pandas as pd

from src.research.analysis.contextual_relaxation_domain import (
    ContextualStudyEdge,
    ObservationPartitionIdentity,
    RelaxationAccountingRecord,
)
from src.research.candidate.candidate_mask_index import (
    CandidateMaskIndex,
)
from src.research.candidate.candidate_prefix_mask_state import (
    CandidatePrefixMaskState,
)
from src.research.candidate.canonical import (
    canonical_candidate_name,
)
from src.research.candidate.filters import CandidateFilter
from src.research.candidate.parser import CandidateParser
from src.research.candidate.walk_forward_candidate_filter import (
    WalkForwardCandidateFilter,
)
from src.research.walk_forward.frozen_boundaries import (
    FrozenParentYearBoundaries,
)


_DISTANCE_COLUMNS = {
    "pdh_distance_bucket": "distance_from_pdh_atr",
    "pdl_distance_bucket": "distance_from_pdl_atr",
}


class ContextualSupportAccountant:
    def __init__(
        self,
        candidate_filter: CandidateFilter | None = None,
    ) -> None:
        self._candidate_filter = (
            candidate_filter or CandidateFilter()
        )
        self._value_normalizer = WalkForwardCandidateFilter()
        self._parser = CandidateParser()

    def account(
        self,
        *,
        edge: ContextualStudyEdge,
        observations: pd.DataFrame,
        partition_identity: ObservationPartitionIdentity,
        boundaries: FrozenParentYearBoundaries,
        boundary_identity: str,
    ) -> tuple[RelaxationAccountingRecord, ...]:
        self._validate_inputs(
            edge=edge,
            observations=observations,
            partition_identity=partition_identity,
        )
        transformed = boundaries.apply(
            parent_candidate=edge.parent_candidate,
            test_year=partition_identity.test_year,
            observations=observations,
        )
        parent_source_filters = self._parse_canonical(
            edge.parent_candidate
        )
        parent_filters = self._normalize_filters(
            parent_source_filters
        )
        child_filters = self._normalized_filters(
            edge.child_candidate
        )
        mask_index = CandidateMaskIndex(transformed)
        prefix_state = CandidatePrefixMaskState()
        parent_mask = self._resolve(
            observations=transformed,
            filters=parent_filters,
            mask_index=mask_index,
            prefix_state=prefix_state,
        ).copy()
        child_mask = self._resolve(
            observations=transformed,
            filters=child_filters,
            mask_index=mask_index,
            prefix_state=prefix_state,
        ).copy()
        predicate_mask = mask_index.get(
            transformed,
            edge.removed_property_name,
            self._normalized_value(
                edge.removed_property_name,
                edge.removed_property_value,
            ),
        )
        predicate_resolved = transformed[
            edge.removed_property_name
        ].notna()
        distance_column = _DISTANCE_COLUMNS.get(
            edge.removed_property_name
        )
        if distance_column is None:
            raise ValueError(
                "contextual accounting requires a PDH or "
                "PDL distance predicate"
            )
        if distance_column not in transformed.columns:
            raise ValueError(
                f"Missing required distance column: {distance_column}"
            )

        relaxation_evidence: list[
            tuple[
                int,
                str,
                str,
                pd.Series,
                pd.Series,
                pd.Series,
                frozenset[int],
            ]
        ] = []
        for ordinal, predicate_name in enumerate(
            edge.relaxation_predicates
        ):
            if predicate_name not in parent_filters:
                raise ValueError(
                    "relaxation predicate is not present in "
                    f"parent candidate: {predicate_name}"
                )
            relaxed_filters = dict(parent_filters)
            relaxed_filters.pop(predicate_name)
            predicate_value = parent_source_filters[
                predicate_name
            ]
            relaxed_mask = self._resolve(
                observations=transformed,
                filters=relaxed_filters,
                mask_index=mask_index,
                prefix_state=prefix_state,
            ).copy()
            added_mask = relaxed_mask & ~parent_mask
            removed_mask = parent_mask & ~relaxed_mask
            violation_mask = (
                added_mask
                & predicate_resolved
                & ~predicate_mask
            )
            violation_identities = (
                self._identity_set_for_mask(
                    observations=transformed,
                    mask=violation_mask,
                )
            )
            relaxation_evidence.append(
                (
                    ordinal,
                    predicate_name,
                    predicate_value,
                    relaxed_mask,
                    added_mask,
                    removed_mask,
                    violation_identities,
                )
            )

        witness_intersection = (
            relaxation_evidence[0][-1]
            & relaxation_evidence[1][-1]
        )
        witness_intersection_identity_sha256 = (
            self._identity_set_hash(
                witness_intersection
            )
        )
        records: list[RelaxationAccountingRecord] = []
        for (
            ordinal,
            predicate_name,
            predicate_value,
            relaxed_mask,
            added_mask,
            removed_mask,
            violation_identities,
        ) in relaxation_evidence:
            records.append(
                self._record(
                    edge=edge,
                    ordinal=ordinal,
                    predicate_name=predicate_name,
                    predicate_value=predicate_value,
                    observations=transformed,
                    partition_identity=partition_identity,
                    boundary_identity=boundary_identity,
                    parent_mask=parent_mask,
                    child_mask=child_mask,
                    relaxed_mask=relaxed_mask,
                    added_mask=added_mask,
                    removed_mask=removed_mask,
                    predicate_mask=predicate_mask,
                    predicate_resolved=predicate_resolved,
                    distance_column=distance_column,
                    violation_identities=violation_identities,
                    witness_intersection=(
                        witness_intersection
                    ),
                    witness_intersection_identity_sha256=(
                        witness_intersection_identity_sha256
                    ),
                )
            )

        return tuple(records)

    def _normalized_filters(
        self,
        candidate: str,
    ) -> dict[str, object]:
        return self._normalize_filters(
            self._parse_canonical(candidate)
        )

    def _parse_canonical(
        self,
        candidate: str,
    ) -> dict[str, str]:
        parsed = self._parser.parse(candidate)
        if canonical_candidate_name(parsed) != candidate:
            raise ValueError(
                "candidate identity is not canonical: "
                f"{candidate!r}"
            )
        return parsed

    def _normalize_filters(
        self,
        filters: dict[str, str],
    ) -> dict[str, object]:
        return {
            name: self._normalized_value(name, value)
            for name, value in sorted(filters.items())
        }

    def _normalized_value(
        self,
        name: str,
        value: object,
    ) -> object:
        return self._value_normalizer.normalize_value(
            column=name,
            value=value,
        )

    def _resolve(
        self,
        *,
        observations: pd.DataFrame,
        filters: dict[str, object],
        mask_index: CandidateMaskIndex,
        prefix_state: CandidatePrefixMaskState,
    ) -> pd.Series:
        return self._candidate_filter.resolve_mask(
            data=observations,
            filters=filters,
            mask_index=mask_index,
            prefix_mask_state=prefix_state,
        )

    @classmethod
    def _record(
        cls,
        *,
        edge: ContextualStudyEdge,
        ordinal: int,
        predicate_name: str,
        predicate_value: str,
        observations: pd.DataFrame,
        partition_identity: ObservationPartitionIdentity,
        boundary_identity: str,
        parent_mask: pd.Series,
        child_mask: pd.Series,
        relaxed_mask: pd.Series,
        added_mask: pd.Series,
        removed_mask: pd.Series,
        predicate_mask: pd.Series,
        predicate_resolved: pd.Series,
        distance_column: str,
        violation_identities: frozenset[int],
        witness_intersection: frozenset[int],
        witness_intersection_identity_sha256: str,
    ) -> RelaxationAccountingRecord:
        parent_support = int(parent_mask.sum())
        child_support = int(child_mask.sum())
        relaxed_support = int(relaxed_mask.sum())
        added_support = int(added_mask.sum())
        removed_support = int(removed_mask.sum())
        support_delta = relaxed_support - parent_support
        distance = pd.to_numeric(
            observations[distance_column],
            errors="coerce",
        )
        added_distance = distance.loc[added_mask]
        added_timestamps = pd.to_datetime(
            observations.loc[added_mask, "timestamp"],
            errors="raise",
        )
        partition_timestamps = pd.to_datetime(
            observations["timestamp"],
            errors="raise",
        )

        return RelaxationAccountingRecord(
            edge_identity_hash=edge.edge_identity_hash,
            test_year=partition_identity.test_year,
            relaxation_ordinal=ordinal,
            predicate_name=predicate_name,
            predicate_value=predicate_value,
            partition_identity=partition_identity,
            boundary_identity=boundary_identity,
            parent_mask_identity_sha256=(
                cls._mask_identity_hash(
                    observations=observations,
                    mask=parent_mask,
                )
            ),
            child_mask_identity_sha256=(
                cls._mask_identity_hash(
                    observations=observations,
                    mask=child_mask,
                )
            ),
            relaxed_mask_identity_sha256=(
                cls._mask_identity_hash(
                    observations=observations,
                    mask=relaxed_mask,
                )
            ),
            violation_witness_identity_sha256=(
                cls._identity_set_hash(
                    violation_identities
                )
            ),
            violation_witness_identity_count=len(
                violation_identities
            ),
            witness_overlap_count=len(
                witness_intersection
            ),
            witness_intersection_identity_sha256=(
                witness_intersection_identity_sha256
            ),
            parent_support=parent_support,
            child_support=child_support,
            relaxed_support=relaxed_support,
            added_support=added_support,
            removed_support=removed_support,
            parent_satisfaction_count=cls._count(
                parent_mask & predicate_mask
            ),
            parent_violation_count=cls._count(
                parent_mask
                & predicate_resolved
                & ~predicate_mask
            ),
            relaxed_satisfaction_count=cls._count(
                relaxed_mask & predicate_mask
            ),
            relaxed_violation_count=cls._count(
                relaxed_mask
                & predicate_resolved
                & ~predicate_mask
            ),
            added_satisfaction_count=cls._count(
                added_mask & predicate_mask
            ),
            added_violation_count=cls._count(
                added_mask
                & predicate_resolved
                & ~predicate_mask
            ),
            support_delta=support_delta,
            support_delta_fraction=(
                support_delta / relaxed_support
                if relaxed_support
                else 0.0
            ),
            exact_negative_half_count=int(
                added_distance.eq(-0.5).sum()
            ),
            exact_positive_half_count=int(
                added_distance.eq(0.5).sum()
            ),
            below_count=int(
                added_distance.le(-0.5).sum()
            ),
            near_count=int(
                (
                    added_distance.gt(-0.5)
                    & added_distance.le(0.5)
                ).sum()
            ),
            above_count=int(
                added_distance.gt(0.5).sum()
            ),
            null_count=cls._count(
                added_mask & ~predicate_resolved
            ),
            unresolved_count=cls._count(
                added_mask & ~predicate_resolved
            ),
            warmup_count=int(
                added_distance.isna().sum()
            ),
            duplicate_count=int(
                added_timestamps.duplicated().sum()
            ),
            partition_duplicate_identity_count=int(
                partition_timestamps.duplicated().sum()
            ),
            off_parent_support=added_support,
            ordered_observation_identity_sha256=(
                cls._ordered_identity_hash(
                    added_timestamps
                )
            ),
            evidence_status="Complete",
            failure_reason=None,
        )

    @staticmethod
    def _count(mask: pd.Series) -> int:
        return int(mask.sum())

    @staticmethod
    def _ordered_identity_hash(
        timestamps: pd.Series,
    ) -> str:
        values = np.ascontiguousarray(
            timestamps.astype("int64").to_numpy(),
            dtype=">i8",
        )
        return (
            "sha256:"
            + hashlib.sha256(
                values.tobytes(order="C")
            ).hexdigest()
        )

    @classmethod
    def _mask_identity_hash(
        cls,
        *,
        observations: pd.DataFrame,
        mask: pd.Series,
    ) -> str:
        return cls._identity_set_hash(
            cls._identity_set_for_mask(
                observations=observations,
                mask=mask,
            )
        )

    @staticmethod
    def _identity_set_for_mask(
        *,
        observations: pd.DataFrame,
        mask: pd.Series,
    ) -> frozenset[int]:
        timestamps = pd.to_datetime(
            observations.loc[mask, "timestamp"],
            errors="raise",
        )
        if timestamps.isna().any():
            raise ValueError(
                "observation timestamps must not be null"
            )
        return frozenset(
            int(value)
            for value in timestamps.astype("int64")
        )

    @staticmethod
    def _identity_set_hash(
        identities: frozenset[int],
    ) -> str:
        ordered = sorted(identities)
        payload = (
            b"MDE-OBSERVATION-IDENTITY-SET\0"
            + struct.pack(">Q", len(ordered))
            + b"".join(
                struct.pack(">q", identity)
                for identity in ordered
            )
        )
        return (
            "sha256:"
            + hashlib.sha256(payload).hexdigest()
        )

    @staticmethod
    def _validate_inputs(
        *,
        edge: ContextualStudyEdge,
        observations: pd.DataFrame,
        partition_identity: ObservationPartitionIdentity,
    ) -> None:
        if len(observations) != partition_identity.row_count:
            raise ValueError(
                "partition row_count does not match observations"
            )
        if "timestamp" not in observations.columns:
            raise ValueError(
                "observations require timestamp"
            )
        if partition_identity.test_year <= 0:
            raise ValueError("test_year must be positive")
        if not isinstance(edge, ContextualStudyEdge):
            raise TypeError(
                "edge must be a ContextualStudyEdge"
            )
