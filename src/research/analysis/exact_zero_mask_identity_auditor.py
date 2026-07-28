from __future__ import annotations

import gc
import hashlib
import json
from dataclasses import dataclass
from typing import Iterable, Mapping

import numpy as np
import pandas as pd

from src.research.analysis.canonical_observation_mask import (
    MASK_ENCODING_VERSION,
    CanonicalObservationMaskEncoder,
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
from src.research.observations.repository import (
    ObservationCacheRepository,
)
from src.research.walk_forward.incremental import (
    IncrementalWalkForward,
)


AUDIT_CONTRACT_VERSION = 1
SCHEDULED_TEST_YEARS = tuple(range(2016, 2027))
WALK_FORWARD_REGIME_COLUMNS = frozenset(
    {
        "atr_regime",
        "range_compression_regime",
        "parkinson_volatility_regime",
    }
)


@dataclass(frozen=True)
class ExactZeroAuditEdge:
    child_candidate: str
    child_depth: int
    parent_candidate: str
    parent_depth: int
    removed_property: str
    removed_property_value: str
    edge_identity_hash: str


@dataclass(frozen=True)
class ExactZeroMaskAuditRecord:
    child_candidate: str
    parent_candidate: str
    removed_property: str
    edge_identity_hash: str
    test_year: int
    partition_identity: str
    partition_row_count: int
    child_mask_sha256: str
    parent_mask_sha256: str
    child_selected_count: int
    parent_selected_count: int
    child_mean_r: float | None
    parent_mean_r: float | None
    mask_length: int
    masks_identical: bool
    first_difference_position: int | None
    differing_position_count: int
    evidence_status: str
    failure_reason: str | None
    contract_version: int = AUDIT_CONTRACT_VERSION
    encoder_version: int = MASK_ENCODING_VERSION


class ExactZeroMaskIdentityAuditor:
    def __init__(
        self,
        encoder: CanonicalObservationMaskEncoder | None = None,
    ) -> None:
        self._encoder = (
            encoder or CanonicalObservationMaskEncoder()
        )

    def compare(
        self,
        *,
        child_candidate: str,
        parent_candidate: str,
        removed_property: str,
        edge_identity_hash: str,
        child_mask: pd.Series,
        parent_mask: pd.Series,
        partition_identity: Mapping[str, object],
        outcome_values: pd.Series | None = None,
    ) -> ExactZeroMaskAuditRecord:
        expected_length = int(
            partition_identity["partition_row_count"]
        )
        if (
            len(child_mask) != expected_length
            or len(parent_mask) != expected_length
        ):
            raise ValueError(
                "mask length must equal partition row count"
            )
        if not child_mask.index.equals(parent_mask.index):
            raise ValueError(
                "child and parent index identity and ordering "
                "must match"
            )

        child_encoded = self._encoder.encode(
            mask=child_mask,
            identity={
                **partition_identity,
                "candidate": child_candidate,
            },
        )
        parent_encoded = self._encoder.encode(
            mask=parent_mask,
            identity={
                **partition_identity,
                "candidate": parent_candidate,
            },
        )

        child_values = child_mask.to_numpy(
            dtype=np.bool_,
            copy=False,
        )
        parent_values = parent_mask.to_numpy(
            dtype=np.bool_,
            copy=False,
        )
        differing = np.flatnonzero(
            child_values != parent_values
        )
        identical = differing.size == 0
        hashes_equal = (
            child_encoded.sha256
            == parent_encoded.sha256
        )
        if identical != hashes_equal:
            raise ValueError(
                "mask hash and structural equality conflict"
            )
        child_mean_r = self._selected_mean(
            mask=child_mask,
            outcome_values=outcome_values,
        )
        parent_mean_r = self._selected_mean(
            mask=parent_mask,
            outcome_values=outcome_values,
        )

        return ExactZeroMaskAuditRecord(
            child_candidate=child_candidate,
            parent_candidate=parent_candidate,
            removed_property=removed_property,
            edge_identity_hash=edge_identity_hash,
            test_year=int(partition_identity["year"]),
            partition_identity=self._partition_identity(
                partition_identity
            ),
            partition_row_count=int(
                partition_identity[
                    "partition_row_count"
                ]
            ),
            child_mask_sha256=child_encoded.sha256,
            parent_mask_sha256=parent_encoded.sha256,
            child_selected_count=(
                child_encoded.selected_count
            ),
            parent_selected_count=(
                parent_encoded.selected_count
            ),
            child_mean_r=child_mean_r,
            parent_mean_r=parent_mean_r,
            mask_length=child_encoded.mask_length,
            masks_identical=identical,
            first_difference_position=(
                int(differing[0])
                if differing.size
                else None
            ),
            differing_position_count=int(
                differing.size
            ),
            evidence_status="Completed",
            failure_reason=None,
        )

    def audit(
        self,
        *,
        edges: Iterable[ExactZeroAuditEdge],
        repository: ObservationCacheRepository,
        observation_inventory: Mapping[int, str],
        edge_batch_size: int = 5,
    ) -> list[ExactZeroMaskAuditRecord]:
        ordered_edges = tuple(
            sorted(
                edges,
                key=lambda edge: (
                    edge.child_candidate,
                    edge.removed_property,
                    edge.parent_candidate,
                ),
            )
        )
        if edge_batch_size < 1:
            raise ValueError(
                "edge_batch_size must be positive"
            )
        records: list[ExactZeroMaskAuditRecord] = []
        for start in range(
            0,
            len(ordered_edges),
            edge_batch_size,
        ):
            batch = ordered_edges[
                start : start + edge_batch_size
            ]
            records.extend(
                self._audit_batch(
                    edges=batch,
                    repository=repository,
                    observation_inventory=(
                        observation_inventory
                    ),
                )
            )
        return sorted(
            records,
            key=lambda record: (
                record.child_candidate,
                record.removed_property,
                record.parent_candidate,
                record.test_year,
            ),
        )

    def _audit_batch(
        self,
        *,
        edges: tuple[ExactZeroAuditEdge, ...],
        repository: ObservationCacheRepository,
        observation_inventory: Mapping[int, str],
    ) -> list[ExactZeroMaskAuditRecord]:
        candidate_names = sorted(
            {
                candidate
                for edge in edges
                for candidate in (
                    edge.child_candidate,
                    edge.parent_candidate,
                )
            }
        )
        parsed = {
            candidate: self._parse_canonical(candidate)
            for candidate in candidate_names
        }
        engines = {
            candidate: IncrementalWalkForward()
            for candidate in candidate_names
        }
        candidate_filter = CandidateFilter()
        dynamic_filter = WalkForwardCandidateFilter()
        records: list[ExactZeroMaskAuditRecord] = []
        seen_years: list[int] = []

        for year, observations in repository.iter_years():
            seen_years.append(year)
            expected_partition_hash = (
                observation_inventory.get(year)
            )
            if expected_partition_hash is None:
                raise ValueError(
                    f"missing observation inventory year: {year}"
                )
            partition_identity = (
                self._build_partition_identity(
                    year=year,
                    observations=observations,
                    partition_sha256=(
                        expected_partition_hash
                    ),
                )
            )
            mask_index = CandidateMaskIndex(observations)
            prefix_state = CandidatePrefixMaskState()
            masks: dict[str, pd.Series] = {}

            for candidate in candidate_names:
                static_filters, dynamic_filters = (
                    self._split_filters(parsed[candidate])
                )
                static_observations = (
                    candidate_filter.apply(
                        observations,
                        static_filters,
                        mask_index=mask_index,
                        prefix_mask_state=prefix_state,
                    )
                )
                engine = engines[candidate]
                has_training = (
                    engine.train_end_year is not None
                )
                transformed = (
                    engine.transform_and_update_year(
                        year=year,
                        observations=static_observations,
                    )
                )
                if not has_training:
                    continue
                selected = dynamic_filter.apply(
                    observations=transformed,
                    filters=dynamic_filters,
                )
                full_mask = pd.Series(
                    False,
                    index=observations.index,
                    dtype=bool,
                )
                if not selected.index.is_unique:
                    raise ValueError(
                        "selected observation index is not unique"
                    )
                if not selected.index.isin(
                    observations.index
                ).all():
                    raise ValueError(
                        "selected observation index is outside "
                        "the annual partition"
                    )
                full_mask.loc[selected.index] = True
                masks[candidate] = full_mask

            if year in SCHEDULED_TEST_YEARS:
                for edge in edges:
                    records.append(
                        self.compare(
                            child_candidate=(
                                edge.child_candidate
                            ),
                            parent_candidate=(
                                edge.parent_candidate
                            ),
                            removed_property=(
                                edge.removed_property
                            ),
                            edge_identity_hash=(
                                edge.edge_identity_hash
                            ),
                            child_mask=masks[
                                edge.child_candidate
                            ],
                            parent_mask=masks[
                                edge.parent_candidate
                            ],
                            partition_identity=(
                                partition_identity
                            ),
                            outcome_values=observations[
                                "outcome_value"
                            ],
                        )
                    )
            del masks
            del prefix_state
            del mask_index
            del observations
            gc.collect()

        expected_years = [2015, *SCHEDULED_TEST_YEARS]
        if seen_years != expected_years:
            raise ValueError(
                "observation years must be exactly "
                f"{expected_years}"
            )
        expected_records = len(edges) * len(
            SCHEDULED_TEST_YEARS
        )
        if len(records) != expected_records:
            raise ValueError(
                "edge-year reconciliation failed"
            )
        del engines
        gc.collect()
        return records

    @staticmethod
    def _selected_mean(
        *,
        mask: pd.Series,
        outcome_values: pd.Series | None,
    ) -> float | None:
        if outcome_values is None:
            return None
        if not mask.index.equals(outcome_values.index):
            raise ValueError(
                "outcome index identity and ordering must match"
            )
        selected = outcome_values.loc[mask]
        if selected.empty:
            return None
        return float(selected.mean())

    @staticmethod
    def _split_filters(
        filters: Mapping[str, object],
    ) -> tuple[dict[str, object], dict[str, object]]:
        return (
            {
                key: value
                for key, value in filters.items()
                if key
                not in WALK_FORWARD_REGIME_COLUMNS
            },
            {
                key: value
                for key, value in filters.items()
                if key in WALK_FORWARD_REGIME_COLUMNS
            },
        )

    @staticmethod
    def _parse_canonical(
        candidate: str,
    ) -> dict[str, str]:
        parsed = CandidateParser().parse(candidate)
        if canonical_candidate_name(parsed) != candidate:
            raise ValueError(
                "candidate identity is not canonical: "
                f"{candidate!r}"
            )
        return parsed

    @staticmethod
    def _build_partition_identity(
        *,
        year: int,
        observations: pd.DataFrame,
        partition_sha256: str,
    ) -> dict[str, object]:
        if "timestamp" not in observations.columns:
            raise ValueError(
                "observation partition requires timestamp"
            )
        if not observations.index.is_unique:
            raise ValueError(
                "observation index must be unique"
            )
        timestamps = pd.to_datetime(
            observations["timestamp"],
            errors="raise",
        )
        if timestamps.isna().any():
            raise ValueError(
                "observation timestamps must not be null"
            )
        if timestamps.duplicated().any():
            raise ValueError(
                "observation timestamps must be unique"
            )
        if not timestamps.is_monotonic_increasing:
            raise ValueError(
                "observation timestamps must be ordered"
            )
        timestamp_values = np.ascontiguousarray(
            timestamps.astype("int64").to_numpy(),
            dtype=">i8",
        )
        index_payload = json.dumps(
            list(observations.index),
            ensure_ascii=False,
            separators=(",", ":"),
        ).encode("utf-8")
        return {
            "year": year,
            "partition_sha256": (
                partition_sha256.removeprefix(
                    "sha256:"
                )
            ),
            "partition_row_count": len(observations),
            "observation_identity": (
                "unique-timestamp-nanoseconds-v1"
            ),
            "observation_order_sha256": (
                hashlib.sha256(
                    timestamp_values.tobytes(order="C")
                ).hexdigest()
            ),
            "index_identity": (
                "sha256:"
                + hashlib.sha256(
                    index_payload
                ).hexdigest()
            ),
            "fold_identity": f"test-year:{year}",
        }

    @staticmethod
    def _partition_identity(
        identity: Mapping[str, object],
    ) -> str:
        payload = {
            key: identity[key]
            for key in (
                "year",
                "partition_sha256",
                "partition_row_count",
                "observation_identity",
                "observation_order_sha256",
                "index_identity",
                "fold_identity",
            )
        }
        encoded = json.dumps(
            payload,
            allow_nan=False,
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
        return (
            "sha256:"
            + hashlib.sha256(encoded).hexdigest()
        )
