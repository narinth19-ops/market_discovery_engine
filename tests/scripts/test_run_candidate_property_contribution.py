from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest

from scripts.run_candidate_property_contribution import (
    EXECUTION_SUMMARY_NAME,
    FOLD_COLUMNS,
    FOLD_NAME,
    MANIFEST_NAME,
    PROVENANCE_NAME,
    SUMMARY_COLUMNS,
    SUMMARY_NAME,
    hash_file,
    run,
)
from src.research.provenance.canonical import (
    compute_research_run_id,
)


def _write_json(
    path: Path,
    payload: dict,
) -> None:
    path.write_text(
        json.dumps(
            payload,
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )


def _write_inputs(
    tmp_path: Path,
) -> dict[str, Path]:
    child_evidence = tmp_path / "child.csv"
    child_folds = tmp_path / "child-folds.csv"
    child_provenance = tmp_path / "child.provenance.json"
    parent_lattice = tmp_path / "lattice.csv"
    parent_folds = tmp_path / "parent-folds.csv"
    parent_provenance = tmp_path / "parent.provenance.json"
    configuration = tmp_path / "config.yaml"

    pd.DataFrame(
        {"candidate": ["child"]}
    ).to_csv(child_evidence, index=False)
    years = list(range(2016, 2027))
    pd.DataFrame(
        {
            "candidate": ["child"] * 11,
            "test_year": years,
            "mean_r": [1.0] * 11,
        }
    ).to_csv(child_folds, index=False)
    configuration.write_text(
        "version: 1\n",
        encoding="utf-8",
    )
    child_identity = {
        "schema_version": 1,
        "workflow": {
            "name": "test_child",
            "version": 1,
        },
        "inputs": {
            "observation_partitions": [],
        },
    }
    child_run_id = compute_research_run_id(
        child_identity
    )
    _write_json(
        child_provenance,
        {
            "schema_version": 1,
            "run_id": child_run_id,
            "identity": child_identity,
        },
    )

    parent_identity = {
        "schema_version": 1,
        "workflow": {
            "name": "test_parent",
            "version": 1,
        },
        "inputs": {
            "focused_child_source": {
                "sha256": hash_file(child_evidence),
            },
            "child_provenance": {
                "sha256": hash_file(child_provenance),
                "run_id": child_run_id,
            },
            "candidate_discovery_config": {
                "sha256": hash_file(configuration),
            },
            "observation_partitions": [],
        },
    }
    parent_run_id = compute_research_run_id(
        parent_identity
    )
    pd.DataFrame(
        [
            {
                "child_candidate": "child",
                "child_depth": 4,
                "removed_property_name": "feature_a",
                "removed_property_value": "high",
                "parent_candidate": "parent-supported",
                "parent_depth": 3,
                "lattice_run_id": parent_run_id,
            },
            {
                "child_candidate": "child",
                "child_depth": 4,
                "removed_property_name": "feature_b",
                "removed_property_value": "low",
                "parent_candidate": "parent-unsupported",
                "parent_depth": 3,
                "lattice_run_id": parent_run_id,
            },
        ]
    ).to_csv(parent_lattice, index=False)
    pd.DataFrame(
        {
            "parent_candidate": (
                ["parent-supported"] * 11
                + ["parent-unsupported"] * 10
            ),
            "test_year": years + years[:-1],
            "mean_r": [0.0] * 21,
        }
    ).to_csv(parent_folds, index=False)
    _write_json(
        parent_provenance,
        {
            "schema_version": 1,
            "run_id": parent_run_id,
            "identity": parent_identity,
            "outputs": {
                "parent_evidence_lattice.csv": {
                    "sha256": hash_file(parent_lattice),
                },
                "parent_evidence_walk_forward.csv": {
                    "sha256": hash_file(parent_folds),
                },
            },
        },
    )
    return {
        "child_evidence_path": child_evidence,
        "child_fold_evidence_path": child_folds,
        "child_provenance_path": child_provenance,
        "parent_lattice_path": parent_lattice,
        "parent_fold_evidence_path": parent_folds,
        "parent_provenance_path": parent_provenance,
        "configuration_path": configuration,
    }


def _run(
    *,
    paths: dict[str, Path],
    output_dir: Path,
) -> dict[str, object]:
    return run(
        **paths,
        output_dir=output_dir,
        expected_edge_count=2,
        expected_supported_count=1,
        expected_unsupported_count=1,
        git_commit="fixed-commit",
    )


def test_run_publishes_supported_and_unsupported_edges(
    tmp_path: Path,
) -> None:
    paths = _write_inputs(tmp_path)
    output_dir = tmp_path / "output"

    result = _run(
        paths=paths,
        output_dir=output_dir,
    )

    assert result["edge_count"] == 2
    assert result["supported_count"] == 1
    assert result["unsupported_count"] == 1
    summary = pd.read_csv(
        output_dir / SUMMARY_NAME
    )
    folds = pd.read_csv(
        output_dir / FOLD_NAME
    )
    assert list(summary.columns) == SUMMARY_COLUMNS
    assert list(folds.columns) == FOLD_COLUMNS
    assert len(summary) == 2
    assert len(folds) == 11

    supported = summary.loc[
        summary["evidence_status"].eq("Supported")
    ].iloc[0]
    assert supported["removed_property"] == "feature_a"
    assert supported["mean_delta"] == 1.0
    assert supported["p_value"] == 2 / 2048
    assert supported["q_value"] == supported["p_value"]
    assert supported["aligned_years"] == "|".join(
        str(year) for year in range(2016, 2027)
    )

    unsupported = summary.loc[
        summary["evidence_status"].eq("Unsupported")
    ].iloc[0]
    assert unsupported["child_candidate"] == "child"
    assert (
        unsupported["parent_candidate"]
        == "parent-unsupported"
    )
    assert unsupported["removed_property"] == "feature_b"
    assert (
        unsupported["unsupported_reason"]
        == "incomplete_fold_evidence"
    )
    scientific_columns = [
        "aligned_years",
        "mean_delta",
        "median_delta",
        "std_delta",
        "min_delta",
        "max_delta",
        "positive_fold_count",
        "negative_fold_count",
        "zero_fold_count",
        "positive_fold_ratio",
        "direction",
        "p_value",
        "q_value",
        "ci_lower",
        "ci_upper",
        "bootstrap_seed",
    ]
    assert unsupported[scientific_columns].isna().all()


def test_run_writes_bound_provenance_and_verified_manifest(
    tmp_path: Path,
) -> None:
    paths = _write_inputs(tmp_path)
    output_dir = tmp_path / "output"

    result = _run(
        paths=paths,
        output_dir=output_dir,
    )

    provenance = json.loads(
        (output_dir / PROVENANCE_NAME).read_text(
            encoding="utf-8"
        )
    )
    manifest = json.loads(
        (output_dir / MANIFEST_NAME).read_text(
            encoding="utf-8"
        )
    )
    assert provenance["run_id"] == result["run_id"]
    assert provenance["run_id"] == (
        compute_research_run_id(
            provenance["identity"]
        )
    )
    assert provenance["identity"]["code"] == {
        "git_commit": "fixed-commit"
    }
    serialized_identity = json.dumps(
        provenance["identity"]
    )
    assert str(tmp_path) not in serialized_identity
    assert "hostname" not in serialized_identity
    assert "timestamp" not in serialized_identity
    assert provenance["identity"]["parameters"][
        "bh_family"
    ] == "all_supported_first_order_edges"
    assert set(manifest["artifacts"]) == {
        SUMMARY_NAME,
        FOLD_NAME,
        PROVENANCE_NAME,
        EXECUTION_SUMMARY_NAME,
    }
    for name, record in manifest["artifacts"].items():
        assert record["sha256"] == hash_file(
            output_dir / name
        )


def test_run_is_byte_deterministic(
    tmp_path: Path,
) -> None:
    paths = _write_inputs(tmp_path)
    first_dir = tmp_path / "first"
    second_dir = tmp_path / "second"

    first = _run(
        paths=paths,
        output_dir=first_dir,
    )
    second = _run(
        paths=paths,
        output_dir=second_dir,
    )

    assert first["run_id"] == second["run_id"]
    for name in (
        SUMMARY_NAME,
        FOLD_NAME,
        PROVENANCE_NAME,
        MANIFEST_NAME,
        EXECUTION_SUMMARY_NAME,
    ):
        assert (
            first_dir / name
        ).read_bytes() == (
            second_dir / name
        ).read_bytes()


def test_run_fails_closed_on_input_hash_mismatch(
    tmp_path: Path,
) -> None:
    paths = _write_inputs(tmp_path)
    paths["child_evidence_path"].write_text(
        "candidate\nchanged\n",
        encoding="utf-8",
    )

    with pytest.raises(
        ValueError,
        match="child evidence hash mismatch",
    ):
        _run(
            paths=paths,
            output_dir=tmp_path / "output",
        )

    assert not (tmp_path / "output").exists()


def test_run_refuses_to_overwrite_immutable_output(
    tmp_path: Path,
) -> None:
    paths = _write_inputs(tmp_path)
    output_dir = tmp_path / "output"
    output_dir.mkdir()

    with pytest.raises(
        FileExistsError,
        match="immutable output already exists",
    ):
        _run(
            paths=paths,
            output_dir=output_dir,
        )


def test_run_fails_closed_on_configuration_hash_mismatch(
    tmp_path: Path,
) -> None:
    paths = _write_inputs(tmp_path)
    paths["configuration_path"].write_text(
        "version: changed\n",
        encoding="utf-8",
    )

    with pytest.raises(
        ValueError,
        match="configuration hash mismatch",
    ):
        _run(
            paths=paths,
            output_dir=tmp_path / "output",
        )

    assert not (tmp_path / "output").exists()
