from __future__ import annotations

from copy import deepcopy
import re

import pytest

from src.research.provenance.canonical import (
    compute_research_run_id,
)


def test_research_run_id_is_stable_for_identical_inputs_and_changes_with_data() -> None:
    identity = {
        "schema_version": 1,
        "workflow": {
            "name": "baseline_edge_research",
            "version": 1,
        },
        "code": {
            "git_commit": "abc123",
            "source_tree_sha256": "1" * 64,
        },
        "data_inputs": [
            {
                "role": "observations_2024",
                "path": "data/cache/observations/observations_2024.parquet",
                "sha256": "2" * 64,
            },
        ],
        "configurations": [
            {
                "role": "candidate_discovery",
                "path": "configs/research/candidate_discovery.yaml",
                "sha256": "3" * 64,
            },
        ],
        "environment": {
            "python": "3.12.0",
            "dependencies": {
                "numpy": "2.0.0",
                "pandas": "2.2.0",
            },
        },
        "determinism": {
            "random_seeds": {
                "feature_boundaries": 42,
            },
            "partial_forward_years": [
                2026,
            ],
        },
    }

    reordered_identity = {
        key: identity[key]
        for key in reversed(identity)
    }

    first_run_id = compute_research_run_id(identity)
    repeated_run_id = compute_research_run_id(
        reordered_identity
    )

    changed_data_identity = deepcopy(identity)
    changed_data_identity["data_inputs"][0][
        "sha256"
    ] = "4" * 64

    changed_data_run_id = compute_research_run_id(
        changed_data_identity
    )

    assert first_run_id == repeated_run_id
    assert first_run_id.startswith("sha256:")
    assert changed_data_run_id != first_run_id


def test_nested_mapping_key_order_does_not_change_run_id() -> None:
    first = {
        "workflow": {
            "name": "baseline",
            "parameters": {
                "max_depth": 3,
                "include_single_dimension": False,
            },
        },
        "environment": {
            "dependencies": {
                "numpy": "2.0.0",
                "pandas": "2.2.0",
            },
        },
    }
    reordered = {
        "environment": {
            "dependencies": {
                "pandas": "2.2.0",
                "numpy": "2.0.0",
            },
        },
        "workflow": {
            "parameters": {
                "include_single_dimension": False,
                "max_depth": 3,
            },
            "name": "baseline",
        },
    }

    assert (
        compute_research_run_id(first)
        == compute_research_run_id(reordered)
    )


def test_list_order_changes_run_id() -> None:
    first = {
        "ordered_stages": [
            "discovery",
            "validation",
        ],
    }
    reordered = {
        "ordered_stages": [
            "validation",
            "discovery",
        ],
    }

    assert (
        compute_research_run_id(first)
        != compute_research_run_id(reordered)
    )


@pytest.mark.parametrize(
    "value",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
    ],
)
def test_non_finite_numeric_values_are_rejected(
    value: float,
) -> None:
    with pytest.raises(
        ValueError,
        match="Out of range float values",
    ):
        compute_research_run_id(
            {
                "metric": value,
            }
        )


def test_run_id_has_exact_sha256_format() -> None:
    run_id = compute_research_run_id(
        {
            "workflow": "baseline",
        }
    )

    assert re.fullmatch(
        r"sha256:[0-9a-f]{64}",
        run_id,
    )
