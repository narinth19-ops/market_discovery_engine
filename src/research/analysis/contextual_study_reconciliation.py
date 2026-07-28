from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import hashlib
import struct

from src.research.analysis.contextual_relaxation_domain import (
    ContextualStudyEdge,
    EdgeMechanismClassification,
    ObservationPartitionIdentity,
    RelaxationAccountingRecord,
    StudyReconciliation,
)


_EMPTY_IDENTITY = (
    "sha256:"
    + hashlib.sha256(
        b"MDE-OBSERVATION-IDENTITY-SET\0"
        + struct.pack(">Q", 0)
    ).hexdigest()
)


@dataclass(frozen=True)
class ContextualStudyReconciliationConfiguration:
    expected_edges: tuple[ContextualStudyEdge, ...]
    expected_years: tuple[int, ...]
    partition_identities: tuple[ObservationPartitionIdentity, ...]
    boundary_identities: tuple[tuple[str, int, str], ...]

    def __post_init__(self) -> None:
        if not self.expected_edges:
            raise ValueError("expected_edges must not be empty")
        if (
            not self.expected_years
            or len(set(self.expected_years)) != len(self.expected_years)
            or tuple(sorted(self.expected_years)) != self.expected_years
        ):
            raise ValueError(
                "expected_years must be unique and chronological"
            )
        edge_hashes = tuple(
            edge.edge_identity_hash for edge in self.expected_edges
        )
        if len(set(edge_hashes)) != len(edge_hashes):
            raise ValueError("expected edge identities must be unique")
        partition_years = tuple(
            identity.test_year for identity in self.partition_identities
        )
        if partition_years != self.expected_years:
            raise ValueError(
                "partition identities must cover expected years "
                "in chronological order"
            )
        expected_boundary_keys = {
            (edge_hash, year)
            for edge_hash in edge_hashes
            for year in self.expected_years
        }
        boundary_keys = [
            (edge_hash, year)
            for edge_hash, year, _ in self.boundary_identities
        ]
        if (
            len(boundary_keys) != len(set(boundary_keys))
            or set(boundary_keys) != expected_boundary_keys
        ):
            raise ValueError(
                "boundary identities must cover every edge-year"
            )


class ContextualStudyReconciler:
    def __init__(
        self,
        configuration: ContextualStudyReconciliationConfiguration,
    ) -> None:
        self._configuration = configuration

    def reconcile(
        self,
        *,
        edges: tuple[ContextualStudyEdge, ...],
        records: tuple[RelaxationAccountingRecord, ...],
        classifications: tuple[EdgeMechanismClassification, ...],
    ) -> StudyReconciliation:
        expected_hashes = {
            edge.edge_identity_hash
            for edge in self._configuration.expected_edges
        }
        observed_edge_hashes = [
            edge.edge_identity_hash for edge in edges
        ]
        unique_observed_edges = set(observed_edge_hashes)
        edge_duplicates = self._duplicate_count(
            observed_edge_hashes
        )

        expected_record_keys = {
            (edge_hash, year, ordinal)
            for edge_hash in expected_hashes
            for year in self._configuration.expected_years
            for ordinal in (0, 1)
        }
        record_keys = [
            (
                record.edge_identity_hash,
                record.test_year,
                record.relaxation_ordinal,
            )
            for record in records
        ]
        unique_record_keys = set(record_keys)
        duplicate_records = self._duplicate_count(record_keys)
        missing_records = len(
            expected_record_keys - unique_record_keys
        )
        orphan_records = len(
            {
                key
                for key in unique_record_keys
                if key[0] not in expected_hashes
            }
        )

        classification_hashes = [
            classification.edge_identity_hash
            for classification in classifications
        ]
        unique_classification_hashes = set(classification_hashes)
        duplicate_classifications = self._duplicate_count(
            classification_hashes
        )
        missing_classifications = len(
            expected_hashes - unique_classification_hashes
        )
        orphan_classifications = len(
            unique_classification_hashes - expected_hashes
        )
        missing_edges = len(expected_hashes - unique_observed_edges)
        orphan_edges = len(unique_observed_edges - expected_hashes)

        structural_loss = (
            edge_duplicates
            + missing_edges
            + orphan_edges
            + duplicate_classifications
            + missing_classifications
            + orphan_classifications
            + orphan_records
        )
        evidence_inconsistencies = self._evidence_inconsistencies(
            records=records,
            classifications=classifications,
            expected_record_keys=expected_record_keys,
        )
        silent_loss = structural_loss + evidence_inconsistencies

        expected_classifications = {
            classification.edge_identity_hash: classification
            for classification in classifications
            if classification.edge_identity_hash in expected_hashes
        }
        classified = sum(
            classification.mechanism_identified
            for classification in expected_classifications.values()
        )
        unresolved = sum(
            not classification.mechanism_identified
            for classification in expected_classifications.values()
        )
        reconciled = (
            unique_observed_edges == expected_hashes
            and unique_record_keys == expected_record_keys
            and unique_classification_hashes == expected_hashes
            and duplicate_records == 0
            and missing_records == 0
            and silent_loss == 0
            and classified + unresolved == len(expected_hashes)
        )
        return StudyReconciliation(
            expected_edge_count=len(expected_hashes),
            observed_edge_count=len(unique_observed_edges),
            expected_record_count=len(expected_record_keys),
            observed_record_count=len(records),
            classified_edge_count=classified,
            unresolved_edge_count=unresolved,
            duplicate_record_count=duplicate_records,
            missing_record_count=missing_records,
            silent_loss_count=silent_loss,
            reconciled=reconciled,
        )

    def _evidence_inconsistencies(
        self,
        *,
        records: tuple[RelaxationAccountingRecord, ...],
        classifications: tuple[EdgeMechanismClassification, ...],
        expected_record_keys: set[tuple[str, int, int]],
    ) -> int:
        partitions = {
            identity.test_year: identity
            for identity in self._configuration.partition_identities
        }
        boundaries = {
            (edge_hash, year): identity
            for edge_hash, year, identity
            in self._configuration.boundary_identities
        }
        expected_records = tuple(
            record
            for record in records
            if (
                record.edge_identity_hash,
                record.test_year,
                record.relaxation_ordinal,
            )
            in expected_record_keys
        )
        inconsistencies = sum(
            record.partition_identity
            != partitions[record.test_year]
            or record.boundary_identity
            != boundaries[
                (record.edge_identity_hash, record.test_year)
            ]
            for record in expected_records
        )
        grouped: dict[
            tuple[str, int],
            list[RelaxationAccountingRecord],
        ] = {}
        for record in expected_records:
            grouped.setdefault(
                (record.edge_identity_hash, record.test_year),
                [],
            ).append(record)
        for pair in grouped.values():
            if len(pair) != 2:
                continue
            left, right = sorted(
                pair,
                key=lambda record: record.relaxation_ordinal,
            )
            if (
                left.parent_support != right.parent_support
                or left.parent_mask_identity_sha256
                != right.parent_mask_identity_sha256
                or left.child_support != right.child_support
                or left.child_mask_identity_sha256
                != right.child_mask_identity_sha256
            ):
                inconsistencies += 1
            if (
                left.witness_overlap_count
                != right.witness_overlap_count
                or left.witness_intersection_identity_sha256
                != right.witness_intersection_identity_sha256
                or left.witness_overlap_count
                > min(
                    left.violation_witness_identity_count,
                    right.violation_witness_identity_count,
                )
                or (
                    left.witness_intersection_identity_sha256
                    == _EMPTY_IDENTITY
                )
                != (left.witness_overlap_count == 0)
            ):
                inconsistencies += 1
        inconsistencies += sum(
            (
                record.violation_witness_identity_sha256
                == _EMPTY_IDENTITY
            )
            != (record.violation_witness_identity_count == 0)
            for record in expected_records
        )

        counts_by_edge = Counter(
            record.edge_identity_hash
            for record in expected_records
        )
        for classification in classifications:
            if classification.edge_identity_hash not in counts_by_edge:
                continue
            count = counts_by_edge[classification.edge_identity_hash]
            if (
                classification.expected_record_count
                != len(self._configuration.expected_years) * 2
                or classification.observed_record_count != count
            ):
                inconsistencies += 1
        return inconsistencies

    @staticmethod
    def _duplicate_count(values: list[object]) -> int:
        return len(values) - len(set(values))
