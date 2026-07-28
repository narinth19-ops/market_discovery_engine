from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from dataclasses import asdict
from pathlib import Path
from typing import Iterable, Mapping

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.research.analysis.exact_zero_mask_identity_auditor import (
    AUDIT_CONTRACT_VERSION,
    SCHEDULED_TEST_YEARS,
    ExactZeroAuditEdge,
    ExactZeroMaskAuditRecord,
    ExactZeroMaskIdentityAuditor,
)
from src.research.analysis.canonical_observation_mask import (
    MASK_ENCODING_VERSION,
)
from src.research.observations.repository import (
    ObservationCacheRepository,
)
from src.research.provenance.canonical import (
    compute_research_run_id,
)


RUNNER_VERSION = 1
SERIALIZATION_VERSION = 1
SUMMARY_NAME = "exact_zero_mask_identity_summary.csv"
DETAIL_NAME = "exact_zero_mask_identity_details.csv"
PROVENANCE_NAME = "provenance.json"
MANIFEST_NAME = "manifest.json"
EXECUTION_SUMMARY_NAME = "execution_summary.md"
EXPECTED_EDGE_COUNT = 203
EXPECTED_DETAIL_COUNT = 2233
EDGE_BATCH_SIZE = 2
EXPECTED_CONTRIBUTION_RUN_ID = (
    "sha256:8fa639d3618a942f119abedaca039b43579da079ff6024c0ecf9fc494d0ba738"
)
EXPECTED_PARENT_RUN_ID = (
    "sha256:54877ffcc6e34f19f6ce7abc2fc445262663713b165d5eb3d90b573cb9a7c191"
)
EXPECTED_PREREGISTRATION_MANIFEST_SHA256 = (
    "cc79f3cacd7ee992c167a966c00ab4ebb67e9a5cd2aa003e2ce61589b383e236"
)
EXPECTED_ARCHITECTURE_MANIFEST_SHA256 = (
    "5795f3e8190809587dd9f140c1f018625c7adced5e94bf04fe3b8948d82a7563"
)

DETAIL_COLUMNS = [
    "edge_identity_hash",
    "child_candidate",
    "child_depth",
    "parent_candidate",
    "parent_depth",
    "removed_property",
    "removed_property_value",
    "test_year",
    "partition_identity",
    "observation_partition_sha256",
    "partition_row_count",
    "child_mask_sha256",
    "parent_mask_sha256",
    "child_selected_count",
    "parent_selected_count",
    "mask_length",
    "masks_identical",
    "first_difference_position",
    "differing_position_count",
    "child_fold_count",
    "parent_fold_count",
    "child_mean_r",
    "parent_mean_r",
    "evidence_status",
    "failure_reason",
    "contract_version",
    "encoder_version",
]
SUMMARY_COLUMNS = [
    "edge_identity_hash",
    "child_candidate",
    "child_depth",
    "parent_candidate",
    "parent_depth",
    "removed_property",
    "removed_property_value",
    "scheduled_year_count",
    "completed_comparison_count",
    "identical_year_count",
    "unequal_year_count",
    "all_years_identical",
    "total_differing_positions",
    "first_unequal_year",
    "evidence_status",
]


def hash_file(
    path: Path,
    *,
    chunk_size: int = 1024 * 1024,
) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(
            lambda: source.read(chunk_size),
            b"",
        ):
            digest.update(chunk)
    return digest.hexdigest()


def get_git_commit() -> str:
    return subprocess.run(
        ["git", "rev-parse", "HEAD"],
        check=True,
        capture_output=True,
        text=True,
        cwd=PROJECT_ROOT,
    ).stdout.strip()


def load_provenance(path: Path) -> dict:
    provenance = json.loads(
        path.read_text(encoding="utf-8")
    )
    identity = provenance.get("identity")
    run_id = provenance.get("run_id")
    if not isinstance(identity, dict) or not isinstance(
        run_id,
        str,
    ):
        raise ValueError(
            "provenance requires identity and run_id"
        )
    if compute_research_run_id(identity) != run_id:
        raise ValueError("provenance run_id mismatch")
    return provenance


def verify_research_manifest(path: Path) -> None:
    manifest = json.loads(path.read_text(encoding="utf-8"))
    artifacts = manifest.get("artifacts")
    if not isinstance(artifacts, dict):
        raise ValueError(
            f"research manifest has no artifacts: {path.name}"
        )
    for name, record in artifacts.items():
        if (
            not isinstance(record, dict)
            or not isinstance(record.get("sha256"), str)
        ):
            raise ValueError(
                f"invalid manifest record: {name}"
            )
        artifact = path.parent / name
        if (
            not artifact.is_file()
            or hash_file(artifact) != record["sha256"]
        ):
            raise ValueError(
                f"research manifest hash mismatch: {name}"
            )


def verify_provenance_output(
    *,
    provenance: Mapping[str, object],
    artifact_name: str,
    path: Path,
) -> None:
    outputs = provenance.get("outputs")
    if not isinstance(outputs, dict):
        raise ValueError("provenance has no outputs")
    record = outputs.get(artifact_name)
    if (
        not isinstance(record, dict)
        or record.get("sha256") != hash_file(path)
    ):
        raise ValueError(
            f"provenance output hash mismatch: {artifact_name}"
        )


def verify_named_provenance_input(
    *,
    provenance: Mapping[str, object],
    input_name: str,
    path: Path,
) -> None:
    identity = provenance.get("identity")
    if not isinstance(identity, dict):
        raise ValueError("provenance has no identity")
    inputs = identity.get("inputs")
    if not isinstance(inputs, dict):
        raise ValueError("provenance has no inputs")
    record = inputs.get(input_name)
    if (
        not isinstance(record, dict)
        or record.get("sha256") != hash_file(path)
    ):
        raise ValueError(
            f"provenance input hash mismatch: {input_name}"
        )


def select_exact_zero_census(
    *,
    contribution_summary: pd.DataFrame,
    contribution_folds: pd.DataFrame,
    parent_lattice: pd.DataFrame,
    expected_edge_count: int = EXPECTED_EDGE_COUNT,
    expected_detail_count: int = EXPECTED_DETAIL_COUNT,
) -> tuple[ExactZeroAuditEdge, ...]:
    required_summary = {
        "child_candidate",
        "child_depth",
        "parent_candidate",
        "parent_depth",
        "removed_property",
        "removed_property_value",
        "std_delta",
        "min_delta",
        "max_delta",
        "zero_fold_count",
        "evidence_status",
        "identity_hash",
    }
    required_folds = {
        "child_candidate",
        "parent_candidate",
        "removed_property",
        "removed_property_value",
        "test_year",
        "delta",
        "identity_hash",
    }
    required_lattice = {
        "child_candidate",
        "parent_candidate",
        "removed_property_name",
        "removed_property_value",
    }
    for frame, required, name in (
        (
            contribution_summary,
            required_summary,
            "contribution summary",
        ),
        (
            contribution_folds,
            required_folds,
            "contribution folds",
        ),
        (parent_lattice, required_lattice, "parent lattice"),
    ):
        missing = required - set(frame.columns)
        if missing:
            raise ValueError(
                f"{name} is missing columns: {sorted(missing)}"
            )

    selected = contribution_summary.loc[
        contribution_summary["evidence_status"].eq(
            "Supported"
        )
        & contribution_summary["removed_property"].isin(
            [
                "pdh_distance_bucket",
                "pdl_distance_bucket",
            ]
        )
        & contribution_summary["std_delta"].eq(0.0)
        & contribution_summary["min_delta"].eq(0.0)
        & contribution_summary["max_delta"].eq(0.0)
        & contribution_summary["zero_fold_count"].eq(
            len(SCHEDULED_TEST_YEARS)
        )
    ].copy()
    edge_key = [
        "child_candidate",
        "parent_candidate",
        "removed_property",
        "removed_property_value",
        "identity_hash",
    ]
    if selected.duplicated(edge_key).any():
        raise ValueError(
            "exact-zero census contains duplicate edges"
        )
    selected_folds = contribution_folds.merge(
        selected.loc[:, edge_key],
        on=edge_key,
        how="inner",
        validate="many_to_one",
    )
    if not selected_folds["delta"].eq(0.0).all():
        raise ValueError(
            "exact-zero census contains non-zero fold delta"
        )
    expected_years = set(SCHEDULED_TEST_YEARS)
    grouped_years = selected_folds.groupby(
        edge_key,
        sort=False,
        dropna=False,
    )["test_year"].agg(list)
    if any(
        len(years) != len(expected_years)
        or set(int(year) for year in years)
        != expected_years
        for years in grouped_years
    ):
        raise ValueError(
            "exact-zero census fold years are incomplete"
        )
    lattice = parent_lattice.rename(
        columns={
            "removed_property_name": "removed_property",
        }
    )
    lattice_key = [
        "child_candidate",
        "parent_candidate",
        "removed_property",
        "removed_property_value",
    ]
    if lattice.duplicated(lattice_key).any():
        raise ValueError(
            "parent lattice contains duplicate edges"
        )
    reconciled = selected.merge(
        lattice.loc[:, lattice_key],
        on=lattice_key,
        how="left",
        validate="one_to_one",
        indicator=True,
    )
    if not reconciled["_merge"].eq("both").all():
        raise ValueError(
            "exact-zero census does not reconcile to parent lattice"
        )
    if len(selected) != expected_edge_count:
        raise ValueError(
            "exact-zero edge count mismatch: "
            f"{len(selected)} != {expected_edge_count}"
        )
    if len(selected_folds) != expected_detail_count:
        raise ValueError(
            "exact-zero edge-year count mismatch: "
            f"{len(selected_folds)} != {expected_detail_count}"
        )
    return tuple(
        ExactZeroAuditEdge(
            child_candidate=str(row.child_candidate),
            child_depth=int(row.child_depth),
            parent_candidate=str(row.parent_candidate),
            parent_depth=int(row.parent_depth),
            removed_property=str(row.removed_property),
            removed_property_value=str(
                row.removed_property_value
            ),
            edge_identity_hash=str(row.identity_hash),
        )
        for row in selected.sort_values(
            [
                "child_candidate",
                "removed_property",
                "parent_candidate",
            ],
            kind="stable",
        ).itertuples(index=False)
    )


def _observation_inventory(
    contribution_provenance: Mapping[str, object],
) -> dict[int, str]:
    identity = contribution_provenance["identity"]
    assert isinstance(identity, dict)
    inputs = identity["inputs"]
    assert isinstance(inputs, dict)
    records = inputs["observation_partitions"]
    if not isinstance(records, list):
        raise ValueError(
            "observation partition inventory must be a list"
        )
    inventory = {
        int(record["year"]): str(record["sha256"])
        for record in records
    }
    if list(inventory) != [
        2015,
        *SCHEDULED_TEST_YEARS,
    ]:
        raise ValueError(
            "observation inventory years are invalid"
        )
    return inventory


def verify_observation_inventory(
    *,
    repository: ObservationCacheRepository,
    inventory: Mapping[int, str],
) -> None:
    files = repository.cache_files()
    actual_years = [
        repository.extract_year(path)
        for path in files
    ]
    if actual_years != list(inventory):
        raise ValueError(
            "observation cache inventory mismatch"
        )
    for path in files:
        year = repository.extract_year(path)
        if hash_file(path) != inventory[year].removeprefix(
            "sha256:"
        ):
            raise ValueError(
                f"observation partition hash mismatch: {year}"
            )


def _fold_lookup(
    *,
    child_folds: pd.DataFrame,
    parent_folds: pd.DataFrame,
) -> tuple[dict[tuple[str, int], tuple[int, float]], dict[
    tuple[str, int], tuple[int, float]
]]:
    child_lookup = {
        (str(row.candidate), int(row.test_year)): (
            int(row.count),
            float(row.mean_r),
        )
        for row in child_folds.itertuples(index=False)
    }
    parent_lookup = {
        (str(row.parent_candidate), int(row.test_year)): (
            int(row.count),
            float(row.mean_r),
        )
        for row in parent_folds.itertuples(index=False)
    }
    return child_lookup, parent_lookup


def build_detail_frame(
    *,
    records: Iterable[ExactZeroMaskAuditRecord],
    edges: Iterable[ExactZeroAuditEdge],
    child_folds: pd.DataFrame,
    parent_folds: pd.DataFrame,
    observation_inventory: Mapping[int, str],
) -> pd.DataFrame:
    edge_by_hash = {
        edge.edge_identity_hash: edge
        for edge in edges
    }
    child_lookup, parent_lookup = _fold_lookup(
        child_folds=child_folds,
        parent_folds=parent_folds,
    )
    rows: list[dict[str, object]] = []
    for record in records:
        edge = edge_by_hash[record.edge_identity_hash]
        child_count, child_mean = child_lookup[
            (edge.child_candidate, record.test_year)
        ]
        parent_count, parent_mean = parent_lookup[
            (edge.parent_candidate, record.test_year)
        ]
        if child_count != record.child_selected_count:
            raise ValueError(
                "child selected-count reconciliation failed"
            )
        if parent_count != record.parent_selected_count:
            raise ValueError(
                "parent selected-count reconciliation failed"
            )
        if (
            record.child_mean_r is None
            or f"{record.child_mean_r:.10f}"
            != f"{child_mean:.10f}"
        ):
            raise ValueError(
                "child mean reconciliation failed"
            )
        if (
            record.parent_mean_r is None
            or f"{record.parent_mean_r:.10f}"
            != f"{parent_mean:.10f}"
        ):
            raise ValueError(
                "parent mean reconciliation failed"
            )
        rows.append(
            {
                **asdict(record),
                "child_depth": edge.child_depth,
                "parent_depth": edge.parent_depth,
                "removed_property_value": (
                    edge.removed_property_value
                ),
                "observation_partition_sha256": (
                    observation_inventory[
                        record.test_year
                    ]
                ),
                "child_fold_count": child_count,
                "parent_fold_count": parent_count,
                "child_mean_r": child_mean,
                "parent_mean_r": parent_mean,
            }
        )
    frame = pd.DataFrame(rows).loc[:, DETAIL_COLUMNS]
    return frame.sort_values(
        [
            "child_candidate",
            "removed_property",
            "parent_candidate",
            "test_year",
        ],
        kind="stable",
        ignore_index=True,
    )


def build_summary_frame(
    details: pd.DataFrame,
) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    keys = [
        "edge_identity_hash",
        "child_candidate",
        "child_depth",
        "parent_candidate",
        "parent_depth",
        "removed_property",
        "removed_property_value",
    ]
    for key, group in details.groupby(
        keys,
        sort=True,
        dropna=False,
    ):
        unequal_years = group.loc[
            ~group["masks_identical"],
            "test_year",
        ]
        rows.append(
            dict(zip(keys, key, strict=True))
            | {
                "scheduled_year_count": len(
                    SCHEDULED_TEST_YEARS
                ),
                "completed_comparison_count": len(group),
                "identical_year_count": int(
                    group["masks_identical"].sum()
                ),
                "unequal_year_count": int(
                    (~group["masks_identical"]).sum()
                ),
                "all_years_identical": bool(
                    group["masks_identical"].all()
                ),
                "total_differing_positions": int(
                    group[
                        "differing_position_count"
                    ].sum()
                ),
                "first_unequal_year": (
                    int(unequal_years.iloc[0])
                    if not unequal_years.empty
                    else None
                ),
                "evidence_status": "Completed",
            }
        )
    return pd.DataFrame(rows).loc[:, SUMMARY_COLUMNS]


def _write_csv(frame: pd.DataFrame, path: Path) -> None:
    frame.to_csv(
        path,
        index=False,
        lineterminator="\n",
        float_format="%.10f",
    )


def run(
    *,
    contribution_summary_path: str | Path,
    contribution_folds_path: str | Path,
    contribution_provenance_path: str | Path,
    parent_lattice_path: str | Path,
    parent_folds_path: str | Path,
    parent_provenance_path: str | Path,
    child_walk_forward_path: str | Path,
    candidate_config_path: str | Path,
    preregistration_manifest_path: str | Path,
    architecture_manifest_path: str | Path,
    cache_dir: str | Path,
    output_dir: str | Path,
    expected_edge_count: int = EXPECTED_EDGE_COUNT,
    expected_detail_count: int = EXPECTED_DETAIL_COUNT,
    expected_contribution_run_id: str = (
        EXPECTED_CONTRIBUTION_RUN_ID
    ),
    expected_parent_run_id: str = EXPECTED_PARENT_RUN_ID,
    expected_preregistration_manifest_sha256: str = (
        EXPECTED_PREREGISTRATION_MANIFEST_SHA256
    ),
    expected_architecture_manifest_sha256: str = (
        EXPECTED_ARCHITECTURE_MANIFEST_SHA256
    ),
    edge_batch_size: int = EDGE_BATCH_SIZE,
    git_commit: str | None = None,
    auditor: ExactZeroMaskIdentityAuditor | None = None,
) -> dict[str, object]:
    output_dir = Path(output_dir)
    if output_dir.exists():
        raise FileExistsError(
            f"immutable output already exists: {output_dir}"
        )
    paths = {
        "contribution_summary": Path(
            contribution_summary_path
        ),
        "contribution_folds": Path(
            contribution_folds_path
        ),
        "contribution_provenance": Path(
            contribution_provenance_path
        ),
        "parent_lattice": Path(parent_lattice_path),
        "parent_folds": Path(parent_folds_path),
        "parent_provenance": Path(
            parent_provenance_path
        ),
        "child_walk_forward": Path(
            child_walk_forward_path
        ),
        "candidate_config": Path(
            candidate_config_path
        ),
        "preregistration_manifest": Path(
            preregistration_manifest_path
        ),
        "architecture_manifest": Path(
            architecture_manifest_path
        ),
    }
    contribution_provenance = load_provenance(
        paths["contribution_provenance"]
    )
    parent_provenance = load_provenance(
        paths["parent_provenance"]
    )
    if (
        contribution_provenance["run_id"]
        != expected_contribution_run_id
    ):
        raise ValueError(
            "unexpected contribution scientific run ID"
        )
    if parent_provenance["run_id"] != expected_parent_run_id:
        raise ValueError(
            "unexpected parent-evidence scientific run ID"
        )
    if (
        hash_file(paths["preregistration_manifest"])
        != expected_preregistration_manifest_sha256
    ):
        raise ValueError(
            "unexpected preregistration manifest hash"
        )
    if (
        hash_file(paths["architecture_manifest"])
        != expected_architecture_manifest_sha256
    ):
        raise ValueError(
            "unexpected architecture manifest hash"
        )
    verify_research_manifest(
        paths["preregistration_manifest"]
    )
    verify_research_manifest(
        paths["architecture_manifest"]
    )
    verify_provenance_output(
        provenance=contribution_provenance,
        artifact_name=paths[
            "contribution_summary"
        ].name,
        path=paths["contribution_summary"],
    )
    verify_provenance_output(
        provenance=contribution_provenance,
        artifact_name=paths[
            "contribution_folds"
        ].name,
        path=paths["contribution_folds"],
    )
    verify_provenance_output(
        provenance=parent_provenance,
        artifact_name=paths["parent_lattice"].name,
        path=paths["parent_lattice"],
    )
    verify_provenance_output(
        provenance=parent_provenance,
        artifact_name=paths["parent_folds"].name,
        path=paths["parent_folds"],
    )
    verify_named_provenance_input(
        provenance=contribution_provenance,
        input_name="child_fold_evidence",
        path=paths["child_walk_forward"],
    )
    verify_named_provenance_input(
        provenance=contribution_provenance,
        input_name="configuration",
        path=paths["candidate_config"],
    )
    contribution_summary = pd.read_csv(
        paths["contribution_summary"]
    )
    contribution_folds = pd.read_csv(
        paths["contribution_folds"]
    )
    parent_lattice = pd.read_csv(
        paths["parent_lattice"]
    )
    parent_folds = pd.read_csv(paths["parent_folds"])
    child_folds = pd.read_csv(
        paths["child_walk_forward"]
    )
    edges = select_exact_zero_census(
        contribution_summary=contribution_summary,
        contribution_folds=contribution_folds,
        parent_lattice=parent_lattice,
        expected_edge_count=expected_edge_count,
        expected_detail_count=expected_detail_count,
    )
    inventory = _observation_inventory(
        contribution_provenance
    )
    repository = ObservationCacheRepository(
        Path(cache_dir)
    )
    verify_observation_inventory(
        repository=repository,
        inventory=inventory,
    )
    records = (
        auditor or ExactZeroMaskIdentityAuditor()
    ).audit(
        edges=edges,
        repository=repository,
        observation_inventory=inventory,
        edge_batch_size=edge_batch_size,
    )
    if len(records) != expected_detail_count:
        raise ValueError(
            "auditor detail-count reconciliation failed"
        )
    details = build_detail_frame(
        records=records,
        edges=edges,
        child_folds=child_folds,
        parent_folds=parent_folds,
        observation_inventory=inventory,
    )
    summary = build_summary_frame(details)
    if (
        len(summary) != expected_edge_count
        or len(details) != expected_detail_count
        or details.duplicated(
            ["edge_identity_hash", "test_year"]
        ).any()
    ):
        raise ValueError(
            "audit output reconciliation failed"
        )

    input_hashes = {
        name: hash_file(path)
        for name, path in sorted(paths.items())
    }
    ordered_edge_hash = hashlib.sha256(
        "\n".join(
            edge.edge_identity_hash
            for edge in edges
        ).encode("utf-8")
    ).hexdigest()
    identity = {
        "schema_version": 1,
        "workflow": {
            "name": "exact_zero_mask_identity_audit",
            "version": RUNNER_VERSION,
        },
        "code": {
            "git_commit": git_commit or get_git_commit(),
        },
        "inputs": {
            name: {"sha256": digest}
            for name, digest in input_hashes.items()
        }
        | {
            "contribution_run_id": (
                contribution_provenance["run_id"]
            ),
            "parent_run_id": parent_provenance[
                "run_id"
            ],
            "observation_partitions": [
                {
                    "year": year,
                    "sha256": digest,
                }
                for year, digest in inventory.items()
            ],
        },
        "parameters": {
            "scheduled_test_years": list(
                SCHEDULED_TEST_YEARS
            ),
            "initial_training_year": 2015,
            "partial_year_policy": (
                "include_frozen_available_partition"
            ),
            "candidate_canonicalization_version": 1,
            "mask_encoder_version": MASK_ENCODING_VERSION,
            "audit_contract_version": (
                AUDIT_CONTRACT_VERSION
            ),
            "serialization_version": (
                SERIALIZATION_VERSION
            ),
            "expected_edge_count": expected_edge_count,
            "expected_detail_count": (
                expected_detail_count
            ),
            "ordered_edge_identity_sha256": (
                ordered_edge_hash
            ),
        },
    }
    run_id = compute_research_run_id(identity)

    output_dir.parent.mkdir(parents=True, exist_ok=True)
    temporary_dir = Path(
        tempfile.mkdtemp(
            prefix=f".{output_dir.name}.",
            dir=output_dir.parent,
        )
    )
    try:
        summary_path = temporary_dir / SUMMARY_NAME
        detail_path = temporary_dir / DETAIL_NAME
        _write_csv(summary, summary_path)
        _write_csv(details, detail_path)
        execution_path = (
            temporary_dir / EXECUTION_SUMMARY_NAME
        )
        identical_comparisons = int(
            details["masks_identical"].sum()
        )
        identical_edges = int(
            summary["all_years_identical"].sum()
        )
        execution_path.write_text(
            "\n".join(
                [
                    "# Exact-Zero Mask Identity Audit",
                    "",
                    f"- Scientific run ID: `{run_id}`",
                    f"- Edges: {len(summary)}",
                    f"- Edge-year comparisons: {len(details)}",
                    (
                        "- Identical edge-years: "
                        f"{identical_comparisons}"
                    ),
                    (
                        "- Unequal edge-years: "
                        f"{len(details) - identical_comparisons}"
                    ),
                    (
                        "- All-years-identical edges: "
                        f"{identical_edges}"
                    ),
                    (
                        "- Edges unequal in at least one year: "
                        f"{len(summary) - identical_edges}"
                    ),
                    "- Statistical inference: none",
                    "- Scientific interpretation: none",
                    "",
                ]
            ),
            encoding="utf-8",
        )
        scientific_paths = {
            SUMMARY_NAME: summary_path,
            DETAIL_NAME: detail_path,
            EXECUTION_SUMMARY_NAME: execution_path,
        }
        scientific_hashes = {
            name: hash_file(path)
            for name, path in sorted(
                scientific_paths.items()
            )
        }
        provenance = {
            "schema_version": 1,
            "run_id": run_id,
            "identity": identity,
            "outputs": {
                name: {"sha256": digest}
                for name, digest in scientific_hashes.items()
            },
        }
        provenance_path = temporary_dir / PROVENANCE_NAME
        provenance_path.write_text(
            json.dumps(
                provenance,
                indent=2,
                sort_keys=True,
            )
            + "\n",
            encoding="utf-8",
        )
        manifest_hashes = scientific_hashes | {
            PROVENANCE_NAME: hash_file(provenance_path)
        }
        manifest_path = temporary_dir / MANIFEST_NAME
        manifest_path.write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "run_id": run_id,
                    "artifacts": {
                        name: {"sha256": digest}
                        for name, digest in sorted(
                            manifest_hashes.items()
                        )
                    },
                },
                indent=2,
                sort_keys=True,
            )
            + "\n",
            encoding="utf-8",
        )
        for name, digest in manifest_hashes.items():
            if hash_file(temporary_dir / name) != digest:
                raise ValueError(
                    f"artifact hash mismatch: {name}"
                )
        os.replace(temporary_dir, output_dir)
    except BaseException:
        shutil.rmtree(
            temporary_dir,
            ignore_errors=True,
        )
        raise

    return {
        "run_id": run_id,
        "edge_count": len(summary),
        "detail_count": len(details),
        "identical_edge_year_count": int(
            details["masks_identical"].sum()
        ),
        "unequal_edge_year_count": int(
            (~details["masks_identical"]).sum()
        ),
        "all_years_identical_edge_count": int(
            summary["all_years_identical"].sum()
        ),
        "output_dir": output_dir,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Audit preregistered exact-zero child/parent "
            "observation-mask identity."
        )
    )
    for option in (
        "contribution-summary",
        "contribution-folds",
        "contribution-provenance",
        "parent-lattice",
        "parent-folds",
        "parent-provenance",
        "child-walk-forward",
        "candidate-config",
        "preregistration-manifest",
        "architecture-manifest",
        "cache-dir",
        "output-dir",
    ):
        parser.add_argument(
            f"--{option}",
            type=Path,
            required=True,
        )
    parser.add_argument(
        "--edge-batch-size",
        type=int,
        default=EDGE_BATCH_SIZE,
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = run(
        contribution_summary_path=args.contribution_summary,
        contribution_folds_path=args.contribution_folds,
        contribution_provenance_path=(
            args.contribution_provenance
        ),
        parent_lattice_path=args.parent_lattice,
        parent_folds_path=args.parent_folds,
        parent_provenance_path=args.parent_provenance,
        child_walk_forward_path=args.child_walk_forward,
        candidate_config_path=args.candidate_config,
        preregistration_manifest_path=(
            args.preregistration_manifest
        ),
        architecture_manifest_path=(
            args.architecture_manifest
        ),
        cache_dir=args.cache_dir,
        output_dir=args.output_dir,
        edge_batch_size=args.edge_batch_size,
    )
    print(
        json.dumps(
            {
                key: str(value)
                if isinstance(value, Path)
                else value
                for key, value in result.items()
            },
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
