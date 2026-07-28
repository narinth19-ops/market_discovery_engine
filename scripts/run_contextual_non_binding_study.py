from __future__ import annotations

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import subprocess
import sys
from typing import Callable

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.research.analysis.contextual_non_binding import (  # noqa: E402
    ContextualClassifierConfiguration,
    ContextualMechanismClassifier,
)
from src.research.analysis.contextual_relaxation_domain import (  # noqa: E402
    ContextualStudyEdge,
    EdgeMechanismClassification,
    ObservationPartitionIdentity,
    RelaxationAccountingRecord,
    StudyReconciliation,
)
from src.research.analysis.contextual_study_reconciliation import (  # noqa: E402
    ContextualStudyReconciler,
    ContextualStudyReconciliationConfiguration,
)
from src.research.analysis.contextual_support_accounting import (  # noqa: E402
    ContextualSupportAccountant,
)
from src.research.observations.repository import (  # noqa: E402
    ObservationCacheRepository,
)
from src.research.provenance.canonical import (  # noqa: E402
    compute_research_run_id,
)
from src.research.reporting.immutable_research_publication import (  # noqa: E402
    ImmutableResearchPublisher,
    hash_file,
)
from src.research.walk_forward.frozen_boundaries import (  # noqa: E402
    FrozenParentYearBoundaries,
)


RUNNER_VERSION = 1
EXPECTED_YEARS = tuple(range(2016, 2027))
EXPECTED_PREREGISTRATION_SHA256 = (
    "cfc2f71743325385426ce678071c41f0ba3c93cd4e881753005da2306aff0a34"
)
EXPECTED_PACKAGE_IDENTITY = (
    "sha256:7d2561fc6250027433fbbb02cfb1acf46b0cef0cefcfa25859f9d696a129e560"
)
EXPECTED_EDGE_CENSUS_SHA256 = (
    "6f4b39d8590cbe2c7fa01d55e3f6db4f3a88e00ad134ce9fdd1ed074649a1818"
)
EXPECTED_PARENT_BOUNDARIES_SHA256 = (
    "0e651f7fb96d03b7228ea9941833e1744a76d3a186a51044761ac73e060cfd91"
)
ACCOUNTING_NAME = "contextual_support_accounting.csv"
CLASSIFICATION_NAME = "contextual_mechanism_classification.csv"
RECONCILIATION_NAME = "contextual_study_reconciliation.json"
SUMMARY_NAME = "contextual_summary.json"
PROVENANCE_NAME = "provenance.json"
MANIFEST_NAME = "manifest.json"
ARTIFACT_NAMES = (
    ACCOUNTING_NAME,
    CLASSIFICATION_NAME,
    RECONCILIATION_NAME,
    SUMMARY_NAME,
    PROVENANCE_NAME,
    MANIFEST_NAME,
)


def get_git_commit() -> str:
    return subprocess.run(
        ["git", "rev-parse", "HEAD"],
        check=True,
        capture_output=True,
        text=True,
        cwd=PROJECT_ROOT,
    ).stdout.strip()


def _verify_preregistration(
    path: Path,
    *,
    expected_sha256: str,
    expected_package_identity: str,
) -> dict[str, object]:
    if hash_file(path) != expected_sha256:
        raise ValueError("unexpected preregistration manifest hash")
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if manifest.get("package_identity") != expected_package_identity:
        raise ValueError("unexpected preregistration package identity")
    identity = manifest.get("identity")
    artifacts = (
        identity.get("artifacts")
        if isinstance(identity, dict)
        else None
    )
    if not isinstance(artifacts, dict):
        raise ValueError("preregistration manifest has no artifacts")
    for name, record in sorted(artifacts.items()):
        artifact = path.parent / name
        if (
            not isinstance(record, dict)
            or not isinstance(record.get("sha256"), str)
            or not artifact.is_file()
            or hash_file(artifact) != record["sha256"]
        ):
            raise ValueError(
                f"preregistration artifact mismatch: {name}"
            )
    return manifest


def _load_edges(
    path: Path,
    *,
    expected_count: int,
) -> tuple[ContextualStudyEdge, ...]:
    frame = pd.read_csv(path)
    required = {
        "edge_identity_hash",
        "child_candidate",
        "parent_candidate",
        "removed_property",
        "removed_property_value",
        "context_dimensions",
    }
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(
            f"edge census is missing columns: {sorted(missing)}"
        )
    if len(frame) != expected_count:
        raise ValueError("incomplete empirical edge census")
    if frame["edge_identity_hash"].duplicated().any():
        raise ValueError("duplicate empirical edge identities")
    edges = []
    for ordinal, row in enumerate(frame.itertuples(index=False)):
        predicates = tuple(
            sorted(
                part.strip()
                for part in str(row.context_dimensions).split("+")
                if part.strip()
            )
        )
        edges.append(
            ContextualStudyEdge(
                edge_ordinal=ordinal,
                child_candidate=str(row.child_candidate),
                parent_candidate=str(row.parent_candidate),
                removed_property_name=str(row.removed_property),
                removed_property_value=str(
                    row.removed_property_value
                ),
                edge_identity_hash=str(row.edge_identity_hash),
                relaxation_predicates=predicates,
            )
        )
    return tuple(edges)


def _partition_files(
    repository: ObservationCacheRepository,
) -> dict[int, Path]:
    files = {
        repository.extract_year(path): path
        for path in repository.cache_files()
        if repository.extract_year(path) in EXPECTED_YEARS
    }
    if tuple(sorted(files)) != EXPECTED_YEARS:
        raise FileNotFoundError(
            "observation cache must cover 2016 through 2026"
        )
    return files


def _accounting_frame(
    records: tuple[RelaxationAccountingRecord, ...],
) -> pd.DataFrame:
    rows = []
    for record in records:
        row = asdict(record)
        partition = row.pop("partition_identity")
        row["partition_row_count"] = partition["row_count"]
        row["partition_sha256"] = partition["sha256"]
        rows.append(row)
    frame = pd.DataFrame(rows)
    if frame.empty:
        return frame
    return frame.sort_values(
        ["edge_identity_hash", "test_year", "relaxation_ordinal"],
        kind="stable",
    )


def _classification_frame(
    classifications: tuple[EdgeMechanismClassification, ...],
) -> pd.DataFrame:
    return pd.DataFrame(
        [asdict(record) for record in classifications]
    ).sort_values("edge_identity_hash", kind="stable")


def _write_json(value: object, path: Path) -> None:
    path.write_text(
        json.dumps(value, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def run(
    *,
    edge_census_path: str | Path,
    preregistration_manifest_path: str | Path,
    parent_boundaries_path: str | Path,
    cache_dir: str | Path,
    output_dir: str | Path,
    expected_preregistration_sha256: str = (
        EXPECTED_PREREGISTRATION_SHA256
    ),
    expected_package_identity: str = EXPECTED_PACKAGE_IDENTITY,
    expected_edge_census_sha256: str = (
        EXPECTED_EDGE_CENSUS_SHA256
    ),
    expected_parent_boundaries_sha256: str = (
        EXPECTED_PARENT_BOUNDARIES_SHA256
    ),
    git_commit: str | None = None,
    repository: ObservationCacheRepository | None = None,
    accountant: ContextualSupportAccountant | None = None,
    classifier_factory: Callable[
        [ContextualClassifierConfiguration],
        ContextualMechanismClassifier,
    ] = ContextualMechanismClassifier,
    reconciler_factory: Callable[
        [ContextualStudyReconciliationConfiguration],
        ContextualStudyReconciler,
    ] = ContextualStudyReconciler,
) -> dict[str, object]:
    output_dir = Path(output_dir)
    publisher = ImmutableResearchPublisher(output_dir)
    paths = {
        "edge_census": Path(edge_census_path),
        "preregistration_manifest": Path(
            preregistration_manifest_path
        ),
        "parent_boundaries": Path(parent_boundaries_path),
    }
    preregistration = _verify_preregistration(
        paths["preregistration_manifest"],
        expected_sha256=expected_preregistration_sha256,
        expected_package_identity=expected_package_identity,
    )
    if (
        hash_file(paths["edge_census"])
        != expected_edge_census_sha256
    ):
        raise ValueError("unexpected empirical edge census hash")
    if (
        hash_file(paths["parent_boundaries"])
        != expected_parent_boundaries_sha256
    ):
        raise ValueError("unexpected parent boundaries hash")
    population = preregistration["identity"]["population"]
    expected_edge_count = int(population["edges"])
    if tuple(population["years"]) != EXPECTED_YEARS:
        raise ValueError("unexpected preregistered study years")
    edges = _load_edges(
        paths["edge_census"],
        expected_count=expected_edge_count,
    )
    boundaries = FrozenParentYearBoundaries(
        paths["parent_boundaries"]
    )
    repository = repository or ObservationCacheRepository(
        Path(cache_dir)
    )
    partition_files = _partition_files(repository)
    boundary_identity = "sha256:" + hash_file(
        paths["parent_boundaries"]
    )
    records: list[RelaxationAccountingRecord] = []
    partition_identities: list[ObservationPartitionIdentity] = []
    accountant = accountant or ContextualSupportAccountant()
    observed_years = []
    for year, observations in repository.iter_years():
        if year not in EXPECTED_YEARS:
            continue
        observed_years.append(year)
        partition = ObservationPartitionIdentity(
            test_year=year,
            row_count=len(observations),
            sha256="sha256:" + hash_file(partition_files[year]),
        )
        partition_identities.append(partition)
        for edge in edges:
            records.extend(
                accountant.account(
                    edge=edge,
                    observations=observations,
                    partition_identity=partition,
                    boundaries=boundaries,
                    boundary_identity=boundary_identity,
                )
            )
    if tuple(observed_years) != EXPECTED_YEARS:
        raise ValueError(
            "observation partitions were not streamed chronologically"
        )
    accounting = tuple(records)
    classifier_config = ContextualClassifierConfiguration(
        expected_years=EXPECTED_YEARS,
        partition_identities=tuple(partition_identities),
        boundary_identities=tuple(
            (year, boundary_identity) for year in EXPECTED_YEARS
        ),
    )
    classifier = classifier_factory(classifier_config)
    classifications = tuple(
        classifier.classify(
            edge=edge,
            records=tuple(
                record
                for record in accounting
                if record.edge_identity_hash
                == edge.edge_identity_hash
            ),
        )
        for edge in edges
    )
    reconciliation_config = (
        ContextualStudyReconciliationConfiguration(
            expected_edges=edges,
            expected_years=EXPECTED_YEARS,
            partition_identities=tuple(partition_identities),
            boundary_identities=tuple(
                (
                    edge.edge_identity_hash,
                    year,
                    boundary_identity,
                )
                for edge in edges
                for year in EXPECTED_YEARS
            ),
        )
    )
    reconciliation = reconciler_factory(
        reconciliation_config
    ).reconcile(
        edges=edges,
        records=accounting,
        classifications=classifications,
    )
    if not reconciliation.reconciled:
        raise ValueError("contextual study reconciliation failed")

    input_hashes = {
        name: hash_file(path)
        for name, path in sorted(paths.items())
    }
    identity = {
        "schema_version": 1,
        "workflow": {
            "name": "contextual_non_binding_study",
            "version": RUNNER_VERSION,
        },
        "code": {"git_commit": git_commit or get_git_commit()},
        "inputs": {
            name: {"sha256": digest}
            for name, digest in input_hashes.items()
        }
        | {
            "observation_partitions": [
                {
                    "year": identity.test_year,
                    "sha256": identity.sha256.removeprefix(
                        "sha256:"
                    ),
                }
                for identity in partition_identities
            ]
        },
        "parameters": {
            "expected_edge_count": expected_edge_count,
            "expected_years": list(EXPECTED_YEARS),
            "relaxations_per_edge_year": 2,
        },
    }
    run_id = compute_research_run_id(identity)
    accounting_frame = _accounting_frame(accounting)
    classification_frame = _classification_frame(
        classifications
    )
    mechanism_counts = {
        mechanism: int(count)
        for mechanism, count in sorted(
            classification_frame["mechanism"]
            .value_counts()
            .items()
        )
    }
    summary = {
        "run_id": run_id,
        "edge_count": len(edges),
        "accounting_record_count": len(accounting),
        "classified_edge_count": (
            reconciliation.classified_edge_count
        ),
        "unresolved_edge_count": (
            reconciliation.unresolved_edge_count
        ),
        "mechanism_counts": mechanism_counts,
        "reconciled": reconciliation.reconciled,
    }

    with publisher as staging:
        accounting_frame.to_csv(
            staging / ACCOUNTING_NAME,
            index=False,
            lineterminator="\n",
        )
        classification_frame.to_csv(
            staging / CLASSIFICATION_NAME,
            index=False,
            lineterminator="\n",
        )
        _write_json(
            asdict(reconciliation),
            staging / RECONCILIATION_NAME,
        )
        _write_json(summary, staging / SUMMARY_NAME)
        scientific_names = ARTIFACT_NAMES[:4]
        scientific_hashes = {
            name: hash_file(staging / name)
            for name in scientific_names
        }
        provenance = {
            "schema_version": 1,
            "run_id": run_id,
            "identity": identity,
            "outputs": {
                name: {"sha256": digest}
                for name, digest in sorted(
                    scientific_hashes.items()
                )
            },
        }
        _write_json(provenance, staging / PROVENANCE_NAME)
        manifest_hashes = scientific_hashes | {
            PROVENANCE_NAME: hash_file(
                staging / PROVENANCE_NAME
            )
        }
        _write_json(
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
            staging / MANIFEST_NAME,
        )
        publisher.verify(ARTIFACT_NAMES)
        publisher.promote()
    return summary | {"output_dir": output_dir}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Run the preregistered Contextual Non-Binding study."
        )
    )
    parser.add_argument("--edge-census", type=Path, required=True)
    parser.add_argument(
        "--preregistration-manifest",
        type=Path,
        required=True,
    )
    parser.add_argument(
        "--parent-boundaries",
        type=Path,
        required=True,
    )
    parser.add_argument("--cache-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument(
        "--expected-preregistration-sha256",
        default=EXPECTED_PREREGISTRATION_SHA256,
    )
    parser.add_argument(
        "--expected-package-identity",
        default=EXPECTED_PACKAGE_IDENTITY,
    )
    parser.add_argument(
        "--expected-edge-census-sha256",
        default=EXPECTED_EDGE_CENSUS_SHA256,
    )
    parser.add_argument(
        "--expected-parent-boundaries-sha256",
        default=EXPECTED_PARENT_BOUNDARIES_SHA256,
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = run(
        edge_census_path=args.edge_census,
        preregistration_manifest_path=(
            args.preregistration_manifest
        ),
        parent_boundaries_path=args.parent_boundaries,
        cache_dir=args.cache_dir,
        output_dir=args.output_dir,
        expected_preregistration_sha256=(
            args.expected_preregistration_sha256
        ),
        expected_package_identity=args.expected_package_identity,
        expected_edge_census_sha256=(
            args.expected_edge_census_sha256
        ),
        expected_parent_boundaries_sha256=(
            args.expected_parent_boundaries_sha256
        ),
    )
    print(
        "Contextual Non-Binding study complete: "
        f"run_id={result['run_id']} "
        f"edges={result['edge_count']} "
        f"records={result['accounting_record_count']} "
        f"reconciled={result['reconciled']}"
    )


if __name__ == "__main__":
    main()
