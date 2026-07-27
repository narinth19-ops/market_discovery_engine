from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from dataclasses import asdict
from pathlib import Path

import pandas as pd

from src.research.analysis.candidate_parent_lattice_builder import (
    CandidateParentEdge,
)
from src.research.analysis.candidate_property_contribution_analyzer import (
    CandidatePropertyContributionAnalyzer,
)
from src.research.provenance.canonical import (
    compute_research_run_id,
)
from src.research.statistics.benjamini_hochberg import (
    BenjaminiHochbergCorrection,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RUNNER_VERSION = 1
ANALYZER_VERSION = 1
SIGN_FLIP_VERSION = 1
BOOTSTRAP_VERSION = 1
BH_VERSION = 1
SUMMARY_SCHEMA_VERSION = 1
FOLD_SCHEMA_VERSION = 1
EXPECTED_EDGE_COUNT = 4500
EXPECTED_SUPPORTED_COUNT = 4116
EXPECTED_UNSUPPORTED_COUNT = 384

SUMMARY_NAME = (
    "validated_candidate_property_contribution.csv"
)
FOLD_NAME = (
    "validated_candidate_property_contribution_folds.csv"
)
PROVENANCE_NAME = "provenance.json"
MANIFEST_NAME = "manifest.json"
EXECUTION_SUMMARY_NAME = "execution_summary.md"

SUMMARY_COLUMNS = [
    "child_candidate",
    "child_depth",
    "parent_candidate",
    "parent_depth",
    "removed_property",
    "removed_property_value",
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
    "evidence_status",
    "unsupported_reason",
    "identity_hash",
    "bootstrap_seed",
]
FOLD_COLUMNS = [
    "child_candidate",
    "parent_candidate",
    "removed_property",
    "removed_property_value",
    "test_year",
    "child_mean_r",
    "parent_mean_r",
    "delta",
    "identity_hash",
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


def _load_provenance(path: Path) -> dict:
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
            "provenance must contain identity and run_id"
        )
    if compute_research_run_id(identity) != run_id:
        raise ValueError(
            "provenance run_id mismatch"
        )
    return provenance


def _edge_identity(
    edge: CandidateParentEdge,
) -> tuple[str, int]:
    encoded = json.dumps(
        asdict(edge),
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    digest = hashlib.sha256(encoded).digest()
    return (
        f"sha256:{digest.hex()}",
        int.from_bytes(
            digest[:8],
            byteorder="big",
            signed=False,
        ),
    )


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


def _write_csv(
    frame: pd.DataFrame,
    path: Path,
) -> None:
    frame.to_csv(
        path,
        index=False,
        lineterminator="\n",
    )


def run(
    *,
    child_evidence_path: str | Path,
    child_fold_evidence_path: str | Path,
    child_provenance_path: str | Path,
    parent_lattice_path: str | Path,
    parent_fold_evidence_path: str | Path,
    parent_provenance_path: str | Path,
    configuration_path: str | Path,
    output_dir: str | Path,
    expected_edge_count: int | None = None,
    expected_supported_count: int | None = None,
    expected_unsupported_count: int | None = None,
    git_commit: str | None = None,
) -> dict[str, object]:
    paths = {
        "child_evidence": Path(child_evidence_path),
        "child_fold_evidence": Path(
            child_fold_evidence_path
        ),
        "child_provenance": Path(
            child_provenance_path
        ),
        "parent_lattice": Path(parent_lattice_path),
        "parent_fold_evidence": Path(
            parent_fold_evidence_path
        ),
        "parent_provenance": Path(
            parent_provenance_path
        ),
        "configuration": Path(configuration_path),
    }
    output_dir = Path(output_dir)
    if output_dir.exists():
        raise FileExistsError(
            f"immutable output already exists: {output_dir}"
        )
    for name, path in paths.items():
        if not path.is_file():
            raise FileNotFoundError(
                f"missing {name}: {path}"
            )

    child_provenance = _load_provenance(
        paths["child_provenance"]
    )
    parent_provenance = _load_provenance(
        paths["parent_provenance"]
    )
    parent_inputs = parent_provenance[
        "identity"
    ].get("inputs", {})
    if (
        parent_inputs.get(
            "focused_child_source",
            {},
        ).get("sha256")
        != hash_file(paths["child_evidence"])
    ):
        raise ValueError(
            "child evidence hash mismatch"
        )
    if (
        parent_inputs.get(
            "child_provenance",
            {},
        ).get("sha256")
        != hash_file(paths["child_provenance"])
    ):
        raise ValueError(
            "child provenance hash mismatch"
        )
    if (
        parent_inputs.get(
            "child_provenance",
            {},
        ).get("run_id")
        != child_provenance["run_id"]
    ):
        raise ValueError(
            "child provenance run_id mismatch"
        )
    if (
        parent_inputs.get(
            "candidate_discovery_config",
            {},
        ).get("sha256")
        != hash_file(paths["configuration"])
    ):
        raise ValueError(
            "configuration hash mismatch"
        )
    parent_outputs = parent_provenance.get(
        "outputs",
        {},
    )
    for input_name, artifact_name in (
        ("parent_lattice", "parent_evidence_lattice.csv"),
        (
            "parent_fold_evidence",
            "parent_evidence_walk_forward.csv",
        ),
    ):
        if (
            parent_outputs.get(
                artifact_name,
                {},
            ).get("sha256")
            != hash_file(paths[input_name])
        ):
            raise ValueError(
                f"{input_name} hash mismatch"
            )

    child_evidence = pd.read_csv(
        paths["child_evidence"]
    )
    child_folds = pd.read_csv(
        paths["child_fold_evidence"]
    )
    lattice = pd.read_csv(
        paths["parent_lattice"]
    )
    parent_folds = pd.read_csv(
        paths["parent_fold_evidence"]
    )
    _validate_columns(
        frame=child_evidence,
        required={"candidate"},
        frame_name="child evidence",
    )
    _validate_columns(
        frame=child_folds,
        required={
            "candidate",
            "test_year",
            "mean_r",
        },
        frame_name="child fold evidence",
    )
    _validate_columns(
        frame=parent_folds,
        required={
            "parent_candidate",
            "test_year",
            "mean_r",
        },
        frame_name="parent fold evidence",
    )
    edge_columns = {
        field.name
        for field in CandidateParentEdge.__dataclass_fields__.values()
    }
    _validate_columns(
        frame=lattice,
        required=edge_columns,
        frame_name="parent lattice",
    )
    if (
        child_evidence["candidate"].isna().any()
        or child_evidence["candidate"].duplicated().any()
    ):
        raise ValueError(
            "child evidence candidates must be unique and non-null"
        )
    if lattice.duplicated(
        sorted(edge_columns)
    ).any():
        raise ValueError(
            "parent lattice contains duplicate edges"
        )

    child_candidates = set(
        child_evidence["candidate"].astype(str)
    )
    lattice_children = set(
        lattice["child_candidate"].astype(str)
    )
    if child_candidates != lattice_children:
        raise ValueError(
            "child evidence and parent lattice candidates differ"
        )
    lattice_run_ids = set(
        lattice["lattice_run_id"].astype(str)
    ) if "lattice_run_id" in lattice else set()
    if lattice_run_ids != {
        parent_provenance["run_id"]
    }:
        raise ValueError(
            "parent lattice run_id mismatch"
        )

    edges = [
        CandidateParentEdge(
            **{
                name: row[name]
                for name in edge_columns
            }
        )
        for _, row in lattice.sort_values(
            [
                "child_candidate",
                "removed_property_name",
                "parent_candidate",
            ],
            kind="stable",
        ).iterrows()
    ]
    child_groups = {
        str(candidate): group
        for candidate, group in child_folds.groupby(
            "candidate",
            sort=False,
        )
    }
    parent_groups = {
        str(candidate): group
        for candidate, group in parent_folds.groupby(
            "parent_candidate",
            sort=False,
        )
    }
    empty_child = child_folds.iloc[0:0]
    empty_parent = parent_folds.iloc[0:0]
    analyzer = CandidatePropertyContributionAnalyzer()
    summary_records: list[dict[str, object]] = []
    fold_records: list[dict[str, object]] = []

    for edge in edges:
        result = analyzer.analyze(
            edge=edge,
            child_folds=child_groups.get(
                edge.child_candidate,
                empty_child,
            ),
            parent_folds=parent_groups.get(
                edge.parent_candidate,
                empty_parent,
            ),
        )
        identity_hash, bootstrap_seed = (
            _edge_identity(edge)
        )
        summary_records.append(
            {
                "child_candidate": result.child_candidate,
                "child_depth": result.child_depth,
                "parent_candidate": result.parent_candidate,
                "parent_depth": result.parent_depth,
                "removed_property": (
                    result.removed_property_name
                ),
                "removed_property_value": (
                    result.removed_property_value
                ),
                "aligned_years": (
                    "|".join(
                        str(fold.test_year)
                        for fold in result.folds
                    )
                    if result.folds
                    else None
                ),
                "mean_delta": result.mean_delta,
                "median_delta": result.median_delta,
                "std_delta": result.std_delta,
                "min_delta": result.min_delta,
                "max_delta": result.max_delta,
                "positive_fold_count": (
                    result.positive_fold_count
                ),
                "negative_fold_count": (
                    result.negative_fold_count
                ),
                "zero_fold_count": (
                    result.zero_fold_count
                ),
                "positive_fold_ratio": (
                    result.positive_fold_ratio
                ),
                "direction": (
                    result.descriptive_direction
                ),
                "p_value": result.sign_flip_p_value,
                "q_value": None,
                "ci_lower": result.bootstrap_ci_lower,
                "ci_upper": result.bootstrap_ci_upper,
                "evidence_status": result.evidence_status,
                "unsupported_reason": (
                    result.unsupported_reason
                ),
                "identity_hash": identity_hash,
                "bootstrap_seed": (
                    bootstrap_seed
                    if result.evidence_status
                    == "Supported"
                    else None
                ),
            }
        )
        fold_records.extend(
            {
                "child_candidate": result.child_candidate,
                "parent_candidate": result.parent_candidate,
                "removed_property": (
                    result.removed_property_name
                ),
                "removed_property_value": (
                    result.removed_property_value
                ),
                "test_year": fold.test_year,
                "child_mean_r": fold.child_mean_r,
                "parent_mean_r": fold.parent_mean_r,
                "delta": fold.delta,
                "identity_hash": identity_hash,
            }
            for fold in result.folds
        )

    summary = pd.DataFrame(
        summary_records,
        columns=SUMMARY_COLUMNS,
    )
    folds = pd.DataFrame(
        fold_records,
        columns=FOLD_COLUMNS,
    )
    supported_mask = summary[
        "evidence_status"
    ].eq("Supported")
    if supported_mask.any():
        corrected = BenjaminiHochbergCorrection().correct(
            summary.loc[
                supported_mask,
                ["p_value"],
            ],
            p_value_column="p_value",
        )
        summary.loc[
            supported_mask,
            "q_value",
        ] = corrected["adjusted_p_value"]

    edge_count = len(summary)
    supported_count = int(supported_mask.sum())
    unsupported_count = edge_count - supported_count
    for actual, expected, name in (
        (edge_count, expected_edge_count, "edge"),
        (
            supported_count,
            expected_supported_count,
            "supported",
        ),
        (
            unsupported_count,
            expected_unsupported_count,
            "unsupported",
        ),
    ):
        if expected is not None and actual != expected:
            raise ValueError(
                f"{name} count mismatch: "
                f"expected {expected}, got {actual}"
            )
    if summary["identity_hash"].duplicated().any():
        raise ValueError(
            "contribution output contains duplicate identities"
        )
    if (
        summary.loc[
            ~supported_mask,
            [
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
            ],
        ]
        .notna()
        .any()
        .any()
    ):
        raise ValueError(
            "unsupported output contains scientific statistics"
        )
    if (
        folds["identity_hash"].nunique()
        != supported_count
        or len(folds)
        != supported_count
        * len(analyzer.SCHEDULED_TEST_YEARS)
    ):
        raise ValueError(
            "supported fold reconciliation failed"
        )

    input_hashes = {
        name: hash_file(path)
        for name, path in sorted(paths.items())
    }
    identity = {
        "schema_version": 1,
        "workflow": {
            "name": "candidate_property_contribution",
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
            "child_run_id": child_provenance["run_id"],
            "parent_run_id": parent_provenance["run_id"],
            "observation_partitions": parent_inputs[
                "observation_partitions"
            ],
        },
        "parameters": {
            "analyzer_version": ANALYZER_VERSION,
            "exact_sign_flip_version": (
                SIGN_FLIP_VERSION
            ),
            "bootstrap_version": BOOTSTRAP_VERSION,
            "bootstrap_resamples": 1000,
            "bootstrap_confidence_level": 0.95,
            "bootstrap_seed_policy": (
                "first_64_bits_of_sha256_edge_identity"
            ),
            "bh_version": BH_VERSION,
            "bh_family": (
                "all_supported_first_order_edges"
            ),
            "scheduled_test_years": list(
                analyzer.SCHEDULED_TEST_YEARS
            ),
        },
        "output_schemas": {
            "summary": SUMMARY_SCHEMA_VERSION,
            "folds": FOLD_SCHEMA_VERSION,
        },
    }
    run_id = compute_research_run_id(identity)

    output_dir.parent.mkdir(
        parents=True,
        exist_ok=True,
    )
    temporary_dir = Path(
        tempfile.mkdtemp(
            prefix=f".{output_dir.name}.",
            dir=output_dir.parent,
        )
    )
    try:
        summary_path = temporary_dir / SUMMARY_NAME
        fold_path = temporary_dir / FOLD_NAME
        execution_summary_path = (
            temporary_dir / EXECUTION_SUMMARY_NAME
        )
        _write_csv(summary, summary_path)
        _write_csv(folds, fold_path)
        execution_summary_path.write_text(
            "\n".join(
                [
                    "# Threshold-Free HP-LOPO Contribution",
                    "",
                    f"- Scientific run ID: `{run_id}`",
                    f"- Edges: {edge_count}",
                    f"- Supported: {supported_count}",
                    f"- Unsupported: {unsupported_count}",
                    (
                        "- Reconciliation: "
                        f"{supported_count} + "
                        f"{unsupported_count} = "
                        f"{edge_count}"
                    ),
                    "- Global BH family: supported edges only",
                    "- Classification: none",
                    "",
                ]
            ),
            encoding="utf-8",
        )
        scientific_paths = {
            SUMMARY_NAME: summary_path,
            FOLD_NAME: fold_path,
            EXECUTION_SUMMARY_NAME: (
                execution_summary_path
            ),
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
        "edge_count": edge_count,
        "supported_count": supported_count,
        "unsupported_count": unsupported_count,
        "output_dir": output_dir,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Publish immutable threshold-free HP-LOPO "
            "contribution evidence."
        )
    )
    parser.add_argument(
        "--child-evidence",
        type=Path,
        required=True,
    )
    parser.add_argument(
        "--child-fold-evidence",
        type=Path,
        required=True,
    )
    parser.add_argument(
        "--child-provenance",
        type=Path,
        required=True,
    )
    parser.add_argument(
        "--parent-lattice",
        type=Path,
        required=True,
    )
    parser.add_argument(
        "--parent-fold-evidence",
        type=Path,
        required=True,
    )
    parser.add_argument(
        "--parent-provenance",
        type=Path,
        required=True,
    )
    parser.add_argument(
        "--configuration",
        type=Path,
        required=True,
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        required=True,
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = run(
        child_evidence_path=args.child_evidence,
        child_fold_evidence_path=(
            args.child_fold_evidence
        ),
        child_provenance_path=args.child_provenance,
        parent_lattice_path=args.parent_lattice,
        parent_fold_evidence_path=(
            args.parent_fold_evidence
        ),
        parent_provenance_path=args.parent_provenance,
        configuration_path=args.configuration,
        output_dir=args.output_dir,
        expected_edge_count=EXPECTED_EDGE_COUNT,
        expected_supported_count=(
            EXPECTED_SUPPORTED_COUNT
        ),
        expected_unsupported_count=(
            EXPECTED_UNSUPPORTED_COUNT
        ),
    )
    print(
        json.dumps(
            {
                key: (
                    str(value)
                    if isinstance(value, Path)
                    else value
                )
                for key, value in result.items()
            },
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
