from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

import pandas as pd
import pytest

from scripts.run_exact_zero_mask_identity_audit import (
    DETAIL_NAME,
    EXECUTION_SUMMARY_NAME,
    MANIFEST_NAME,
    PROVENANCE_NAME,
    SUMMARY_NAME,
    hash_file,
    run,
    select_exact_zero_census,
)
from src.research.analysis.exact_zero_mask_identity_auditor import (
    ExactZeroMaskAuditRecord,
)
from src.research.provenance.canonical import (
    compute_research_run_id,
)


def _write_json(path: Path, value: dict) -> None:
    path.write_text(
        json.dumps(value, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _inputs(tmp_path: Path) -> dict[str, Path]:
    child = "atr_regime=high__session=London"
    parent = "atr_regime=high"
    edge_hash = "sha256:" + "c" * 64
    years = list(range(2016, 2027))

    summary = tmp_path / "contribution.csv"
    pd.DataFrame(
        [
            {
                "child_candidate": child,
                "child_depth": 1,
                "parent_candidate": parent,
                "parent_depth": 0,
                "removed_property": "pdh_distance_bucket",
                "removed_property_value": "near",
                "std_delta": 0.0,
                "min_delta": 0.0,
                "max_delta": 0.0,
                "zero_fold_count": 11,
                "evidence_status": "Supported",
                "identity_hash": edge_hash,
            }
        ]
    ).to_csv(summary, index=False)
    folds = tmp_path / "contribution-folds.csv"
    pd.DataFrame(
        {
            "child_candidate": [child] * 11,
            "parent_candidate": [parent] * 11,
            "removed_property": [
                "pdh_distance_bucket"
            ]
            * 11,
            "removed_property_value": ["near"] * 11,
            "test_year": years,
            "delta": [0.0] * 11,
            "identity_hash": [edge_hash] * 11,
        }
    ).to_csv(folds, index=False)
    lattice = tmp_path / "lattice.csv"
    pd.DataFrame(
        [
            {
                "child_candidate": child,
                "parent_candidate": parent,
                "removed_property_name": (
                    "pdh_distance_bucket"
                ),
                "removed_property_value": "near",
            }
        ]
    ).to_csv(lattice, index=False)
    child_walk_forward = tmp_path / "child-wf.csv"
    pd.DataFrame(
        {
            "candidate": [child] * 11,
            "test_year": years,
            "count": [1] * 11,
            "mean_r": [0.25] * 11,
        }
    ).to_csv(child_walk_forward, index=False)
    parent_folds = tmp_path / "parent-wf.csv"
    pd.DataFrame(
        {
            "parent_candidate": [parent] * 11,
            "test_year": years,
            "count": [1] * 11,
            "mean_r": [0.25] * 11,
        }
    ).to_csv(parent_folds, index=False)
    cache_dir = tmp_path / "cache"
    cache_dir.mkdir()
    inventory = []
    for year in range(2015, 2027):
        path = cache_dir / f"observations_{year}.parquet"
        pd.DataFrame(
            {
                "timestamp": [
                    pd.Timestamp(f"{year}-01-01")
                ],
                "outcome_value": [0.25],
            }
        ).to_parquet(path, index=False)
        inventory.append(
            {"year": year, "sha256": hash_file(path)}
        )

    config = tmp_path / "config.yaml"
    config.write_text("version: 1\n", encoding="utf-8")
    contribution_identity = {
        "schema_version": 1,
        "workflow": {"name": "contribution", "version": 1},
        "inputs": {
            "observation_partitions": inventory,
            "child_fold_evidence": {
                "sha256": hash_file(
                    child_walk_forward
                )
            },
            "configuration": {
                "sha256": hash_file(config)
            },
        },
    }
    contribution_provenance = (
        tmp_path / "contribution.provenance.json"
    )
    _write_json(
        contribution_provenance,
        {
            "identity": contribution_identity,
            "run_id": compute_research_run_id(
                contribution_identity
            ),
            "outputs": {
                summary.name: {
                    "sha256": hash_file(summary)
                },
                folds.name: {
                    "sha256": hash_file(folds)
                },
            },
        },
    )
    parent_identity = {
        "schema_version": 1,
        "workflow": {"name": "parent", "version": 1},
    }
    parent_provenance = (
        tmp_path / "parent.provenance.json"
    )
    _write_json(
        parent_provenance,
        {
            "identity": parent_identity,
            "run_id": compute_research_run_id(
                parent_identity
            ),
            "outputs": {
                lattice.name: {
                    "sha256": hash_file(lattice)
                },
                parent_folds.name: {
                    "sha256": hash_file(parent_folds)
                },
            },
        },
    )
    prereg = tmp_path / "prereg.json"
    architecture = tmp_path / "architecture.json"
    prereg_source = tmp_path / "prereg.md"
    architecture_source = tmp_path / "architecture.md"
    prereg_source.write_text("preregistered\n", encoding="utf-8")
    architecture_source.write_text(
        "approved\n",
        encoding="utf-8",
    )
    _write_json(
        prereg,
        {
            "schema_version": 1,
            "artifacts": {
                prereg_source.name: {
                    "sha256": hash_file(prereg_source)
                }
            },
        },
    )
    _write_json(
        architecture,
        {
            "schema_version": 1,
            "artifacts": {
                architecture_source.name: {
                    "sha256": hash_file(
                        architecture_source
                    )
                }
            },
        },
    )
    return {
        "contribution_summary_path": summary,
        "contribution_folds_path": folds,
        "contribution_provenance_path": (
            contribution_provenance
        ),
        "parent_lattice_path": lattice,
        "parent_folds_path": parent_folds,
        "parent_provenance_path": parent_provenance,
        "child_walk_forward_path": child_walk_forward,
        "candidate_config_path": config,
        "preregistration_manifest_path": prereg,
        "architecture_manifest_path": architecture,
        "cache_dir": cache_dir,
        "expected_contribution_run_id": (
            compute_research_run_id(
                contribution_identity
            )
        ),
        "expected_parent_run_id": (
            compute_research_run_id(parent_identity)
        ),
        "expected_preregistration_manifest_sha256": (
            hash_file(prereg)
        ),
        "expected_architecture_manifest_sha256": (
            hash_file(architecture)
        ),
    }


class _Auditor:
    def audit(self, *, edges, **kwargs):
        edge = edges[0]
        return [
            ExactZeroMaskAuditRecord(
                child_candidate=edge.child_candidate,
                parent_candidate=edge.parent_candidate,
                removed_property=edge.removed_property,
                edge_identity_hash=edge.edge_identity_hash,
                test_year=year,
                partition_identity=f"partition-{year}",
                partition_row_count=1,
                child_mask_sha256="sha256:" + "a" * 64,
                parent_mask_sha256="sha256:" + "a" * 64,
                child_selected_count=1,
                parent_selected_count=1,
                child_mean_r=0.25,
                parent_mean_r=0.25,
                mask_length=1,
                masks_identical=True,
                first_difference_position=None,
                differing_position_count=0,
                evidence_status="Completed",
                failure_reason=None,
            )
            for year in range(2016, 2027)
        ]


def test_run_publishes_deterministic_immutable_audit_package(
    tmp_path: Path,
) -> None:
    paths = _inputs(tmp_path)
    first = tmp_path / "audit-a"
    second = tmp_path / "audit-b"

    first_result = run(
        **paths,
        output_dir=first,
        expected_edge_count=1,
        expected_detail_count=11,
        git_commit="fixed-commit",
        auditor=_Auditor(),
    )
    second_result = run(
        **paths,
        output_dir=second,
        expected_edge_count=1,
        expected_detail_count=11,
        git_commit="fixed-commit",
        auditor=_Auditor(),
    )

    assert first_result["edge_count"] == 1
    assert first_result["detail_count"] == 11
    assert first_result["run_id"] == second_result["run_id"]
    for name in (
        SUMMARY_NAME,
        DETAIL_NAME,
        PROVENANCE_NAME,
        MANIFEST_NAME,
        EXECUTION_SUMMARY_NAME,
    ):
        assert (first / name).read_bytes() == (
            second / name
        ).read_bytes()
    details = pd.read_csv(first / DETAIL_NAME)
    assert len(details) == 11
    assert not {
        "p_value",
        "q_value",
        "bootstrap_ci",
        "tolerance",
        "redundancy_label",
    }.intersection(details.columns)
    with pytest.raises(FileExistsError):
        run(
            **paths,
            output_dir=first,
            expected_edge_count=1,
            expected_detail_count=11,
            git_commit="fixed-commit",
            auditor=_Auditor(),
        )


def test_census_uses_exact_values_and_excludes_unsupported(
    tmp_path: Path,
) -> None:
    paths = _inputs(tmp_path)
    summary = pd.read_csv(
        paths["contribution_summary_path"]
    )
    folds = pd.read_csv(
        paths["contribution_folds_path"]
    )
    lattice = pd.read_csv(paths["parent_lattice_path"])
    rounded = summary.copy()
    rounded["std_delta"] = 1e-15

    with pytest.raises(
        ValueError,
        match="edge count mismatch",
    ):
        select_exact_zero_census(
            contribution_summary=rounded,
            contribution_folds=folds,
            parent_lattice=lattice,
            expected_edge_count=1,
            expected_detail_count=11,
        )

    unsupported = summary.copy()
    unsupported["evidence_status"] = "Unsupported"
    with pytest.raises(
        ValueError,
        match="edge count mismatch",
    ):
        select_exact_zero_census(
            contribution_summary=unsupported,
            contribution_folds=folds,
            parent_lattice=lattice,
            expected_edge_count=1,
            expected_detail_count=11,
        )


def test_script_can_execute_from_repository_root() -> None:
    result = subprocess.run(
        [
            sys.executable,
            "scripts/run_exact_zero_mask_identity_audit.py",
            "--help",
        ],
        cwd=Path(__file__).resolve().parents[2],
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
