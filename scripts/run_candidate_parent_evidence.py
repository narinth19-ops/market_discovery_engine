from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from dataclasses import asdict
from pathlib import Path
from typing import Callable

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from scripts.run_candidate_discovery import (  # noqa: E402
    CANDIDATE_BATCH_SIZE,
    run_candidate_discovery,
)
from src.research.analysis.candidate_parent_lattice_builder import (  # noqa: E402
    CandidateParentLatticeBuilder,
)
from src.research.candidate.canonical import (  # noqa: E402
    canonical_candidate_name,
)
from src.research.candidate.config import (  # noqa: E402
    CandidateDiscoveryConfigLoader,
)
from src.research.candidate.defaults import (  # noqa: E402
    create_static_candidate_source,
    signal_filters_to_base_filters,
)
from src.research.candidate.generator import Candidate  # noqa: E402
from src.research.candidate.parser import CandidateParser  # noqa: E402
from src.research.policy.forward_years import (  # noqa: E402
    PARTIAL_FORWARD_YEARS,
)
from src.research.provenance.canonical import (  # noqa: E402
    compute_research_run_id,
)


CONTRACT_VERSION = 1
BUILDER_VERSION = 1
RUNNER_VERSION = 1
CANONICALIZATION_VERSION = 1
SERIALIZATION_VERSION = 1
EXPECTED_CHILD_DEPTH = 4
OBSERVATION_YEARS = tuple(range(2015, 2027))
SCHEDULED_TEST_YEARS = tuple(range(2016, 2027))

LATTICE_COLUMNS = [
    "child_candidate",
    "child_depth",
    "removed_property_name",
    "removed_property_value",
    "parent_candidate",
    "parent_depth",
    "child_source_run_id",
    "lattice_run_id",
    "contract_version",
    "canonicalization_version",
]
PARENT_COLUMNS = [
    "parent_candidate",
    "parent_depth",
    "source_edge_count",
    "parent_ordinal",
    "lattice_run_id",
    "contract_version",
]
FOLD_EXCLUSION_COLUMNS = [
    "parent_candidate",
    "test_year",
    "reason",
    "parent_source_run_id",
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


def load_child_provenance(path: Path) -> dict:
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
            "child provenance must contain identity and run_id"
        )
    if run_id != compute_research_run_id(identity):
        raise ValueError(
            "child provenance run_id mismatch"
        )
    partitions = (
        identity.get("inputs", {}).get(
            "observation_partitions"
        )
    )
    if not isinstance(partitions, list):
        raise ValueError(
            "child provenance must bind observation partitions"
        )
    years = [
        partition.get("year")
        for partition in partitions
        if isinstance(partition, dict)
    ]
    if (
        len(years) != len(partitions)
        or years != sorted(years)
        or len(years) != len(set(years))
    ):
        raise ValueError(
            "observation partitions must be unique and "
            "chronologically ordered"
        )
    if tuple(years) != OBSERVATION_YEARS:
        raise ValueError(
            "child provenance observation inventory must "
            "cover 2015 through 2026"
        )
    return provenance


def build_identity(
    *,
    child_source_path: Path,
    child_provenance_path: Path,
    child_provenance: dict,
    candidate_config_path: Path,
    base_filters: dict[str, object],
    git_commit: str,
) -> dict:
    return {
        "schema_version": 1,
        "workflow": {
            "name": "candidate_parent_evidence",
            "version": RUNNER_VERSION,
        },
        "code": {
            "git_commit": git_commit,
        },
        "inputs": {
            "focused_child_source": {
                "sha256": hash_file(child_source_path),
            },
            "child_provenance": {
                "sha256": hash_file(
                    child_provenance_path
                ),
                "run_id": child_provenance["run_id"],
            },
            "candidate_discovery_config": {
                "sha256": hash_file(
                    candidate_config_path
                ),
            },
            "observation_partitions": (
                child_provenance["identity"]["inputs"][
                    "observation_partitions"
                ]
            ),
        },
        "parameters": {
            "builder_version": BUILDER_VERSION,
            "contract_version": CONTRACT_VERSION,
            "canonicalization_version": (
                CANONICALIZATION_VERSION
            ),
            "serialization_version": (
                SERIALIZATION_VERSION
            ),
            "expected_child_depth": (
                EXPECTED_CHILD_DEPTH
            ),
            "parent_rule": (
                "remove_one_sorted_non_base_property"
            ),
            "base_filters": {
                key: base_filters[key]
                for key in sorted(base_filters)
            },
            "scheduled_test_years": list(
                SCHEDULED_TEST_YEARS
            ),
            "partial_forward_years": sorted(
                PARTIAL_FORWARD_YEARS
            ),
            "batch_size": CANDIDATE_BATCH_SIZE,
            "execution_mode": (
                "single_process_year_streamed"
            ),
        },
        "output_schemas": {
            "lattice": 1,
            "parent_candidates": 1,
            "parent_fold_evidence": 1,
            "parent_fold_exclusions": 1,
        },
    }


def _write_csv(
    frame: pd.DataFrame,
    path: Path,
) -> None:
    frame.to_csv(
        path,
        index=False,
        lineterminator="\n",
    )


def _validate_fold_evidence(
    frame: pd.DataFrame,
    *,
    expected_parents: set[str],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    required = {
        "candidate",
        "test_year",
        "count",
        "mean_r",
    }
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(
            "parent fold evidence is missing columns: "
            f"{sorted(missing)}"
        )

    result = frame.rename(
        columns={"candidate": "parent_candidate"}
    ).copy()
    result["parent_candidate"] = result[
        "parent_candidate"
    ].map(
        lambda candidate: canonical_candidate_name(
            CandidateParser().parse(candidate)
        )
    )
    if not set(result["parent_candidate"]).issubset(
        expected_parents
    ):
        raise ValueError(
            "parent fold evidence contains an unknown parent"
        )
    if result.duplicated(
        ["parent_candidate", "test_year"]
    ).any():
        raise ValueError(
            "parent fold evidence contains duplicate folds"
        )
    if not set(result["test_year"]).issubset(
        SCHEDULED_TEST_YEARS
    ):
        raise ValueError(
            "parent fold evidence contains an "
            "unscheduled test year"
        )
    numeric_mean_r = pd.to_numeric(
        result["mean_r"],
        errors="coerce",
    )
    numeric_count = pd.to_numeric(
        result["count"],
        errors="coerce",
    )
    if (
        not numeric_count.map(math.isfinite).all()
        or (numeric_count < 0).any()
    ):
        raise ValueError(
            "parent fold evidence contains invalid count"
        )
    finite_mean_r = numeric_mean_r.map(math.isfinite)
    zero_trade = numeric_count.eq(0)
    unsupported = zero_trade | ~finite_mean_r
    exclusions = result.loc[
        unsupported,
        ["parent_candidate", "test_year"],
    ].copy()
    exclusions["reason"] = "nonfinite_mean_r"
    exclusions.loc[
        zero_trade.loc[unsupported].to_numpy(),
        "reason",
    ] = "zero_trade"

    supported = result.loc[~unsupported].copy()
    supported["mean_r"] = numeric_mean_r.loc[
        ~unsupported
    ]
    return (
        supported.sort_values(
            ["parent_candidate", "test_year"],
            kind="stable",
        ).reset_index(drop=True),
        exclusions.sort_values(
            ["parent_candidate", "test_year"],
            kind="stable",
        ).reset_index(drop=True),
    )


def run(
    *,
    child_source_path: str | Path,
    child_provenance_path: str | Path,
    candidate_config_path: str | Path,
    output_dir: str | Path,
    discovery_runner: Callable[..., None] = (
        run_candidate_discovery
    ),
    git_commit: str | None = None,
) -> dict[str, object]:
    child_source_path = Path(child_source_path)
    child_provenance_path = Path(
        child_provenance_path
    )
    candidate_config_path = Path(
        candidate_config_path
    )
    output_dir = Path(output_dir)
    if output_dir.exists():
        raise FileExistsError(
            f"immutable output already exists: {output_dir}"
        )

    child_provenance = load_child_provenance(
        child_provenance_path
    )
    config = CandidateDiscoveryConfigLoader().load(
        candidate_config_path
    )
    base_filters = signal_filters_to_base_filters(
        config.signal_filters
    )
    children = pd.read_csv(child_source_path)
    if "candidate" not in children.columns:
        raise ValueError(
            "child source must contain a candidate column"
        )
    if children["candidate"].isna().any():
        raise ValueError(
            "child source contains null candidates"
        )

    lattice = CandidateParentLatticeBuilder(
        base_filters=base_filters,  # type: ignore[arg-type]
        expected_child_depth=EXPECTED_CHILD_DEPTH,
    ).build(children["candidate"].astype(str))
    identity = build_identity(
        child_source_path=child_source_path,
        child_provenance_path=child_provenance_path,
        child_provenance=child_provenance,
        candidate_config_path=candidate_config_path,
        base_filters=base_filters,
        git_commit=git_commit or get_git_commit(),
    )
    lattice_run_id = compute_research_run_id(
        identity
    )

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
        lattice_frame = pd.DataFrame(
            [
                {
                    **asdict(edge),
                    "child_source_run_id": (
                        child_provenance["run_id"]
                    ),
                    "lattice_run_id": lattice_run_id,
                    "contract_version": CONTRACT_VERSION,
                    "canonicalization_version": (
                        CANONICALIZATION_VERSION
                    ),
                }
                for edge in lattice.edges
            ],
            columns=LATTICE_COLUMNS,
        )
        parent_frame = pd.DataFrame(
            [
                {
                    **asdict(parent),
                    "lattice_run_id": lattice_run_id,
                    "contract_version": CONTRACT_VERSION,
                }
                for parent in lattice.parents
            ],
            columns=PARENT_COLUMNS,
        )
        lattice_path = (
            temporary_dir / "parent_evidence_lattice.csv"
        )
        parent_path = (
            temporary_dir
            / "parent_evidence_candidates.csv"
        )
        _write_csv(lattice_frame, lattice_path)
        _write_csv(parent_frame, parent_path)

        parent_candidates = [
            Candidate(
                name=parent.parent_candidate,
                filters=CandidateParser().parse(
                    parent.parent_candidate
                ),
            )
            for parent in lattice.parents
        ]
        raw_fold_path = (
            temporary_dir
            / ".parent_evidence_raw_walk_forward.csv"
        )
        discovery_runner(
            candidate_source=create_static_candidate_source(
                parent_candidates
            ),
            output_path=raw_fold_path,
            summary_stream_path=(
                temporary_dir
                / ".parent_evidence_summaries.csv"
            ),
            timing_output_path=(
                temporary_dir
                / "parent_evidence_timing.csv"
            ),
            ranking_output_path=(
                temporary_dir
                / "parent_evidence_ranking.csv"
            ),
            forward_report_output_path=(
                temporary_dir
                / "parent_evidence_forward_report.csv"
            ),
            feature_summary_output_path=(
                temporary_dir
                / "parent_evidence_feature_summary.csv"
            ),
            feature_importance_output_path=(
                temporary_dir
                / "parent_evidence_feature_importance.csv"
            ),
            interaction_survival_output_path=(
                temporary_dir
                / "parent_evidence_survival_report.csv"
            ),
            exclusion_output_path=(
                temporary_dir
                / "parent_evidence_exclusions.csv"
            ),
        )
        folds, fold_exclusions = (
            _validate_fold_evidence(
                pd.read_csv(raw_fold_path),
                expected_parents={
                    parent.parent_candidate
                    for parent in lattice.parents
                },
            )
        )
        folds["parent_source_run_id"] = (
            lattice_run_id
        )
        fold_exclusions["parent_source_run_id"] = (
            lattice_run_id
        )
        fold_path = (
            temporary_dir
            / "parent_evidence_walk_forward.csv"
        )
        _write_csv(
            folds,
            fold_path,
        )
        fold_exclusion_path = (
            temporary_dir
            / "parent_evidence_fold_exclusions.csv"
        )
        _write_csv(
            fold_exclusions.loc[
                :,
                FOLD_EXCLUSION_COLUMNS,
            ],
            fold_exclusion_path,
        )
        raw_fold_path.unlink()

        retained_auxiliary_names = {
            "parent_evidence_exclusions.csv",
            "parent_evidence_fold_exclusions.csv",
        }
        for auxiliary_path in temporary_dir.iterdir():
            if (
                auxiliary_path.name.startswith(
                    "parent_evidence_"
                )
                or auxiliary_path.name.startswith(
                    ".parent_evidence_"
                )
            ) and auxiliary_path not in {
                lattice_path,
                parent_path,
                fold_path,
            } and auxiliary_path.name not in (
                retained_auxiliary_names
            ):
                auxiliary_path.unlink()

        core_paths = {
            "parent_evidence_lattice.csv": lattice_path,
            "parent_evidence_candidates.csv": parent_path,
            "parent_evidence_walk_forward.csv": fold_path,
            "parent_evidence_fold_exclusions.csv": (
                fold_exclusion_path
            ),
        }
        exclusion_path = (
            temporary_dir
            / "parent_evidence_exclusions.csv"
        )
        if exclusion_path.exists():
            core_paths[exclusion_path.name] = (
                exclusion_path
            )
        output_hashes = {
            name: hash_file(path)
            for name, path in sorted(core_paths.items())
        }
        provenance = {
            "schema_version": 1,
            "run_id": lattice_run_id,
            "identity": identity,
            "outputs": {
                name: {"sha256": digest}
                for name, digest in output_hashes.items()
            },
        }
        provenance_path = (
            temporary_dir
            / "parent_evidence.provenance.json"
        )
        provenance_path.write_text(
            json.dumps(
                provenance,
                indent=2,
                sort_keys=True,
            )
            + "\n",
            encoding="utf-8",
        )
        manifest_path = (
            temporary_dir / "artifact_sha256.json"
        )
        manifest_path.write_text(
            json.dumps(
                output_hashes,
                indent=2,
                sort_keys=True,
            )
            + "\n",
            encoding="utf-8",
        )
        for name, expected_hash in output_hashes.items():
            if hash_file(temporary_dir / name) != expected_hash:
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
        "run_id": lattice_run_id,
        "child_count": lattice.child_count,
        "edge_count": lattice.edge_count,
        "unique_parent_count": (
            lattice.unique_parent_count
        ),
        "output_dir": output_dir,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Build and evaluate the immutable depth-3 "
            "parent-evidence lattice."
        )
    )
    parser.add_argument(
        "--child-source",
        type=Path,
        required=True,
    )
    parser.add_argument(
        "--child-provenance",
        type=Path,
        required=True,
    )
    parser.add_argument(
        "--candidate-config",
        type=Path,
        default=(
            PROJECT_ROOT
            / "configs/research/candidate_discovery.yaml"
        ),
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
        child_source_path=args.child_source,
        child_provenance_path=args.child_provenance,
        candidate_config_path=args.candidate_config,
        output_dir=args.output_dir,
    )
    print(
        json.dumps(
            {
                key: str(value)
                if isinstance(value, Path)
                else value
                for key, value in result.items()
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
