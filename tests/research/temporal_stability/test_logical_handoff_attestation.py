from __future__ import annotations

from tests.research.temporal_stability._test_physical_factory import (
    forge_validated_physical_dataset,
    make_validated_physical_dataset,
)

from dataclasses import replace
import hashlib

import pytest

from src.research.temporal_stability.logical_views import (
    ValidatedCohortView,
    build_validated_cohort_view,
)
from src.research.temporal_stability.physical_schema_validation import (
    ValidatedPhysicalDataset,
)


def _dataset() -> ValidatedPhysicalDataset:
    raw = b"value\n"

    return make_validated_physical_dataset(
        source_id="S04",
        raw_bytes=raw,
        sha256=hashlib.sha256(raw).hexdigest(),
        byte_count=len(raw),
        authority_type="source-authority",
        contract_version=1,
        source_schema_version=1,
        format="csv",
        field_names=("value",),
        rows=(("value",),),
    )


def test_logical_rejects_physical_payload_mutation_with_old_binding() -> None:
    dataset = _dataset()

    forged = forge_validated_physical_dataset(
        dataset,
        rows=(("forged",),),
    )

    with pytest.raises((TypeError, ValueError)):
        build_validated_cohort_view(
            forged
        )


def test_logical_rejects_physical_digest_binding_mismatch() -> None:
    dataset = forge_validated_physical_dataset(
        _dataset(),
        sha256="0" * 64,
    )

    with pytest.raises((TypeError, ValueError)):
        build_validated_cohort_view(
            dataset
        )


def test_logical_requires_exact_physical_type() -> None:
    with pytest.raises(TypeError):
        build_validated_cohort_view(
            object()
        )


def test_logical_rejects_caller_created_cohort_identity() -> None:
    with pytest.raises((TypeError, ValueError)):
        ValidatedCohortView(
            view_id="invalid",
            view_identity="sha256:" + "0" * 64,
            field_names=(),
            records=(),
            record_count=0,
            identity_count=0,
            input_identities=(),
        )


def test_logical_rejects_invalid_contract_version() -> None:
    dataset = forge_validated_physical_dataset(
        _dataset(),
        contract_version=999,
    )

    with pytest.raises((TypeError, ValueError)):
        build_validated_cohort_view(
            dataset
        )


def test_logical_rejects_raw_bytes_mutation_hidden_by_old_sha256() -> None:
    dataset = _dataset()

    forged = forge_validated_physical_dataset(
        dataset,
        raw_bytes=b"forged\\n",
    )

    with pytest.raises((TypeError, ValueError)):
        build_validated_cohort_view(
            forged
        )


def test_logical_rejects_raw_bytes_with_forged_digest_binding() -> None:
    dataset = _dataset()

    forged = forge_validated_physical_dataset(
        dataset,
        raw_bytes=b"value2\n",
        byte_count=len(b"value2\n"),
    )

    with pytest.raises((TypeError, ValueError)):
        build_validated_cohort_view(
            forged
        )


def test_logical_rejects_dataset_with_stale_physical_identity() -> None:
    dataset = _dataset()

    forged = forge_validated_physical_dataset(
        dataset,
        field_names=("different",),
    )

    with pytest.raises((TypeError, ValueError)):
        build_validated_cohort_view(
            forged
        )


def test_logical_rejects_physical_schema_binding_mismatch() -> None:
    dataset = _dataset()

    forged = forge_validated_physical_dataset(
        dataset,
        source_schema_version=999,
    )

    with pytest.raises((TypeError, ValueError)):
        build_validated_cohort_view(
            forged
        )


def test_logical_rejects_physical_authority_schema_version_mismatch() -> None:
    dataset = _dataset()

    forged = forge_validated_physical_dataset(
        dataset,
        source_schema_version=999,
        source_id="S02",
    )

    with pytest.raises((TypeError, ValueError)):
        build_validated_cohort_view(
            forged
        )


def test_logical_rejects_physical_identity_not_matching_source_payload() -> None:
    dataset = _dataset()

    forged = forge_validated_physical_dataset(
        dataset,
        sha256=hashlib.sha256(b"forged\n").hexdigest(),
    )

    with pytest.raises((TypeError, ValueError)):
        build_validated_cohort_view(
            forged
        )


def test_logical_handoff_rejects_forged_physical_identity_projection() -> None:
    dataset = forge_validated_physical_dataset(
        _dataset(),
        field_names=(
            "candidate",
            "is_significant",
        ),
        rows=(
            ("candidate-a", True),
        ),
    )

    forged = forge_validated_physical_dataset(
        dataset,
        sha256=hashlib.sha256(b"forged\n").hexdigest(),
    )

    with pytest.raises((TypeError, ValueError)):
        build_validated_cohort_view(
            forged
        )
