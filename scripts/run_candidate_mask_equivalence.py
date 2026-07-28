from __future__ import annotations

import csv
import json
from collections import Counter
from dataclasses import asdict
from pathlib import Path
from typing import cast

from src.research.analysis.candidate_mask_equivalence_builder import (
    CandidateMaskEquivalenceBuilder,
)
from src.research.analysis.candidate_mask_equivalence_domain import (
    CandidateMaskEquivalenceEdge,
    CandidateMaskEquivalenceRelationship,
    CandidateRepresentativeAssignment,
    CandidateScientificUniverseIdentity,
    ImplicationDirection,
    RelationshipExplanation,
)
from src.research.analysis.candidate_mask_equivalence_policy import (
    CandidateMaskEquivalencePolicy,
)
from src.research.analysis.candidate_mask_equivalence_reconciler import (
    CandidateMaskEquivalenceReconciler,
)
from src.research.provenance.canonical import compute_research_run_id
from src.research.reporting.immutable_research_publication import (
    ImmutableResearchPublisher,
    hash_file,
)


INPUT_POPULATION = (
    "candidate_mask_equivalence_input_population.csv"
)
INPUT_EDGES = "candidate_mask_equivalence_input_edges.csv"
INPUT_RELATIONSHIPS = (
    "candidate_mask_equivalence_input_relationships.csv"
)
INPUT_UNIVERSE = "candidate_mask_equivalence_input_universe.json"
INPUT_SUMMARY = "candidate_mask_equivalence_input_summary.json"
GROUPS_NAME = "candidate_mask_equivalence_groups.csv"
MEMBERS_NAME = "candidate_mask_equivalence_members.csv"
RELATIONSHIPS_NAME = "candidate_mask_equivalence_relationships.csv"
REPRESENTATIVES_NAME = "candidate_mask_equivalence_representatives.csv"
RECONCILIATION_NAME = (
    "candidate_mask_equivalence_reconciliation.json"
)
SUMMARY_NAME = "candidate_mask_equivalence_summary.json"
PROVENANCE_NAME = "provenance.json"
MANIFEST_NAME = "manifest.json"
RUNNER_CONTRACT_VERSION = 1


def _read_json(path: Path) -> dict[str, object]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path.name} must contain a JSON object")
    return value


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def _write_json(path: Path, value: object) -> None:
    path.write_text(
        json.dumps(value, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _write_csv(
    *,
    path: Path,
    fieldnames: tuple[str, ...],
    rows: list[dict[str, object]],
) -> None:
    with path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(
            output,
            fieldnames=fieldnames,
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(rows)


def _load_and_verify_package(
    package_dir: Path,
) -> tuple[
    str,
    tuple[str, ...],
    CandidateScientificUniverseIdentity,
    tuple[CandidateMaskEquivalenceEdge, ...],
    tuple[CandidateMaskEquivalenceRelationship, ...],
    dict[str, object],
]:
    required = (
        INPUT_POPULATION,
        INPUT_EDGES,
        INPUT_RELATIONSHIPS,
        INPUT_UNIVERSE,
        INPUT_SUMMARY,
        PROVENANCE_NAME,
        MANIFEST_NAME,
    )
    paths = {name: package_dir / name for name in required}
    if any(not path.is_file() for path in paths.values()):
        raise ValueError("frozen input package is incomplete")

    manifest = _read_json(paths[MANIFEST_NAME])
    provenance = _read_json(paths[PROVENANCE_NAME])
    run_id = provenance.get("run_id")
    identity = provenance.get("identity")
    if (
        not isinstance(run_id, str)
        or not isinstance(identity, dict)
        or compute_research_run_id(identity) != run_id
        or manifest.get("run_id") != run_id
    ):
        raise ValueError("input package identity mismatch")

    artifacts = manifest.get("artifacts")
    outputs = provenance.get("outputs")
    if not isinstance(artifacts, dict) or not isinstance(outputs, dict):
        raise ValueError("input package inventory is missing")
    for name in required[:-1]:
        record = artifacts.get(name)
        if (
            not isinstance(record, dict)
            or record.get("sha256") != hash_file(paths[name])
        ):
            raise ValueError(f"input package hash mismatch: {name}")
        if name != PROVENANCE_NAME:
            output_record = outputs.get(name)
            if (
                not isinstance(output_record, dict)
                or output_record.get("sha256") != hash_file(paths[name])
            ):
                raise ValueError(
                    f"input provenance hash mismatch: {name}"
                )

    population_rows = _read_csv(paths[INPUT_POPULATION])
    population = tuple(row.get("candidate", "") for row in population_rows)
    population_identity = compute_research_run_id(
        {
            "contract_version": 1,
            "candidate_population": list(population),
        }
    )

    universe_json = _read_json(paths[INPUT_UNIVERSE])
    raw_partitions = universe_json.get("observation_partitions")
    raw_sources = universe_json.get("source_run_ids")
    if not isinstance(raw_partitions, list) or not isinstance(
        raw_sources,
        list,
    ):
        raise ValueError("input scientific universe is malformed")
    partitions = tuple(
        (int(record[0]), str(record[1]))
        for record in raw_partitions
        if isinstance(record, list) and len(record) == 2
    )
    if len(partitions) != len(raw_partitions):
        raise ValueError("input observation partitions are malformed")
    source_run_ids = tuple(str(value) for value in raw_sources)
    universe_preimage = {
        "contract_version": int(
            universe_json.get("contract_version", 0)
        ),
        "candidate_population_identity_sha256": population_identity,
        "observation_partitions": [
            {"year": year, "sha256": partition_identity}
            for year, partition_identity in partitions
        ],
        "boundary_identity_sha256": universe_json.get(
            "boundary_identity_sha256"
        ),
        "feature_contract_identity_sha256": universe_json.get(
            "feature_contract_identity_sha256"
        ),
        "candidate_contract_identity_sha256": universe_json.get(
            "candidate_contract_identity_sha256"
        ),
        "source_run_ids": list(source_run_ids),
    }
    universe_identity = str(
        universe_json.get("universe_identity_sha256")
    )
    if (
        universe_json.get("candidate_population_identity_sha256")
        != population_identity
        or compute_research_run_id(universe_preimage)
        != universe_identity
    ):
        raise ValueError("input scientific universe identity mismatch")
    universe = CandidateScientificUniverseIdentity(
        universe_identity_sha256=universe_identity,
        observation_partitions=partitions,
        boundary_identity_sha256=str(
            universe_json.get("boundary_identity_sha256")
        ),
        feature_contract_identity_sha256=str(
            universe_json.get("feature_contract_identity_sha256")
        ),
        candidate_contract_identity_sha256=str(
            universe_json.get("candidate_contract_identity_sha256")
        ),
        source_run_ids=source_run_ids,
        contract_version=int(
            universe_json.get("contract_version", 0)
        ),
    )

    edges = tuple(
        CandidateMaskEquivalenceEdge(
            edge_identity_sha256=row["edge_identity_sha256"],
            candidate_a=row["candidate_a"],
            candidate_b=row["candidate_b"],
            scientific_universe_identity_sha256=row[
                "scientific_universe_identity_sha256"
            ],
            annual_mask_identities=tuple(
                (int(year), str(mask_identity))
                for year, mask_identity in json.loads(
                    row["annual_mask_identities"]
                )
            ),
            evidence_run_id=row["evidence_run_id"],
            evidence_complete=row["evidence_complete"] == "True",
            contract_version=int(row["contract_version"]),
        )
        for row in _read_csv(paths[INPUT_EDGES])
    )
    relationships = tuple(
        CandidateMaskEquivalenceRelationship(
            relationship_identity_sha256=row[
                "relationship_identity_sha256"
            ],
            edge_identity_sha256=row["edge_identity_sha256"],
            candidate_a=row["candidate_a"],
            candidate_b=row["candidate_b"],
            explanation=cast(
                RelationshipExplanation,
                row["explanation"],
            ),
            implication_direction=cast(
                ImplicationDirection,
                row["implication_direction"],
            ),
            evidence_run_ids=tuple(
                str(value)
                for value in json.loads(row["evidence_run_ids"])
            ),
        )
        for row in _read_csv(paths[INPUT_RELATIONSHIPS])
    )

    summary = _read_json(paths[INPUT_SUMMARY])
    if (
        summary.get("package_run_id") != run_id
        or summary.get("reconciled") is not True
        or summary.get("population_count") != len(population)
        or summary.get("edge_count") != len(edges)
        or summary.get("relationship_count") != len(relationships)
        or summary.get("orphan_edge_count") != 0
        or summary.get("orphan_relationship_count") != 0
    ):
        raise ValueError("input package accounting mismatch")
    return (
        run_id,
        population,
        universe,
        edges,
        relationships,
        manifest,
    )


def _assignment_rows(
    assignments: tuple[CandidateRepresentativeAssignment, ...],
) -> list[dict[str, object]]:
    return [
        {
            **asdict(assignment),
            "member_candidates": json.dumps(
                assignment.member_candidates,
                separators=(",", ":"),
            ),
        }
        for assignment in sorted(
            assignments,
            key=lambda item: item.assignment_identity_sha256,
        )
    ]


def run(
    *,
    input_package_dir: str | Path,
    output_dir: str | Path,
    expected_population_count: int = 1953,
    expected_edge_count: int = 203,
    expected_relationship_count: int = 304,
    builder: CandidateMaskEquivalenceBuilder | None = None,
    policy: CandidateMaskEquivalencePolicy | None = None,
    reconciler: CandidateMaskEquivalenceReconciler | None = None,
) -> dict[str, object]:
    input_package_dir = Path(input_package_dir)
    output_dir = Path(output_dir)
    (
        input_run_id,
        population,
        universe,
        edges,
        relationships,
        input_manifest,
    ) = _load_and_verify_package(input_package_dir)
    if (
        len(population) != expected_population_count
        or len(edges) != expected_edge_count
        or len(relationships) != expected_relationship_count
    ):
        raise ValueError("frozen input package count mismatch")

    builder = builder or CandidateMaskEquivalenceBuilder()
    groups = builder.build(
        candidate_population=population,
        scientific_universe=universe,
        verified_edges=edges,
        relationships=relationships,
    )
    policy = policy or CandidateMaskEquivalencePolicy()
    assignments = policy.assign(groups)
    reconciler = reconciler or CandidateMaskEquivalenceReconciler()
    reconciliation = reconciler.reconcile(
        candidate_population=population,
        scientific_universe=universe,
        groups=groups,
        representative_assignments=assignments,
        verified_edges=edges,
        relationships=relationships,
    )
    if reconciliation.reconciled is not True:
        raise ValueError("candidate mask equivalence reconciliation failed")

    input_manifest_hash = hash_file(
        input_package_dir / MANIFEST_NAME
    )
    identity = {
        "schema_version": 1,
        "workflow": {
            "name": "candidate_mask_equivalence",
            "version": 1,
        },
        "inputs": {
            "frozen_input_package_run_id": input_run_id,
            "frozen_input_manifest_sha256": input_manifest_hash,
            "scientific_universe_identity_sha256": (
                universe.universe_identity_sha256
            ),
        },
        "parameters": {
            "runner_contract_version": RUNNER_CONTRACT_VERSION,
            "expected_population_count": expected_population_count,
            "expected_edge_count": expected_edge_count,
            "expected_relationship_count": (
                expected_relationship_count
            ),
        },
        "reconciliation_identity_sha256": (
            reconciliation.reconciliation_identity_sha256
        ),
    }
    run_id = compute_research_run_id(identity)
    publisher = ImmutableResearchPublisher(output_dir)
    with publisher as staging:
        groups_path = staging / GROUPS_NAME
        _write_csv(
            path=groups_path,
            fieldnames=(
                "group_identity_sha256",
                "scientific_universe_identity_sha256",
                "member_candidates",
                "relationship_edge_identities",
                "contract_version",
            ),
            rows=[
                {
                    **asdict(group),
                    "member_candidates": json.dumps(
                        group.member_candidates,
                        separators=(",", ":"),
                    ),
                    "relationship_edge_identities": json.dumps(
                        group.relationship_edge_identities,
                        separators=(",", ":"),
                    ),
                }
                for group in sorted(
                    groups,
                    key=lambda item: item.group_identity_sha256,
                )
            ],
        )
        members_path = staging / MEMBERS_NAME
        _write_csv(
            path=members_path,
            fieldnames=(
                "group_identity_sha256",
                "candidate",
                "member_ordinal",
            ),
            rows=[
                {
                    "group_identity_sha256": (
                        group.group_identity_sha256
                    ),
                    "candidate": candidate,
                    "member_ordinal": ordinal,
                }
                for group in sorted(
                    groups,
                    key=lambda item: item.group_identity_sha256,
                )
                for ordinal, candidate in enumerate(
                    group.member_candidates
                )
            ],
        )
        relationships_path = staging / RELATIONSHIPS_NAME
        _write_csv(
            path=relationships_path,
            fieldnames=(
                "relationship_identity_sha256",
                "edge_identity_sha256",
                "candidate_a",
                "candidate_b",
                "explanation",
                "implication_direction",
                "evidence_run_ids",
            ),
            rows=[
                {
                    **asdict(relationship),
                    "evidence_run_ids": json.dumps(
                        relationship.evidence_run_ids,
                        separators=(",", ":"),
                    ),
                }
                for relationship in sorted(
                    relationships,
                    key=lambda item: (
                        item.relationship_identity_sha256
                    ),
                )
            ],
        )
        representatives_path = staging / REPRESENTATIVES_NAME
        _write_csv(
            path=representatives_path,
            fieldnames=(
                "assignment_identity_sha256",
                "group_identity_sha256",
                "representative_identity_sha256",
                "representative_candidate",
                "member_candidates",
                "selection_rule",
                "tie_break_reason",
            ),
            rows=_assignment_rows(assignments),
        )
        reconciliation_path = staging / RECONCILIATION_NAME
        _write_json(reconciliation_path, asdict(reconciliation))
        summary_path = staging / SUMMARY_NAME
        singleton_count = sum(
            len(group.member_candidates) == 1 for group in groups
        )
        _write_json(
            summary_path,
            {
                "schema_version": 1,
                "run_id": run_id,
                "scientific_universe_identity_sha256": (
                    universe.universe_identity_sha256
                ),
                "candidate_count": len(population),
                "member_count": sum(
                    len(group.member_candidates) for group in groups
                ),
                "verified_edge_count": len(edges),
                "relationship_count": len(relationships),
                "relationship_counts": dict(
                    sorted(
                        Counter(
                            relationship.explanation
                            for relationship in relationships
                        ).items()
                    )
                ),
                "group_count": len(groups),
                "singleton_group_count": singleton_count,
                "multi_member_group_count": (
                    len(groups) - singleton_count
                ),
                "representative_count": len(assignments),
                "reconciliation_identity_sha256": (
                    reconciliation.reconciliation_identity_sha256
                ),
                "reconciled": reconciliation.reconciled,
            },
        )
        scientific_paths = {
            GROUPS_NAME: groups_path,
            MEMBERS_NAME: members_path,
            RELATIONSHIPS_NAME: relationships_path,
            REPRESENTATIVES_NAME: representatives_path,
            RECONCILIATION_NAME: reconciliation_path,
            SUMMARY_NAME: summary_path,
        }
        output_hashes = {
            name: hash_file(path)
            for name, path in sorted(scientific_paths.items())
        }
        provenance_path = staging / PROVENANCE_NAME
        _write_json(
            provenance_path,
            {
                "schema_version": 1,
                "run_id": run_id,
                "identity": identity,
                "outputs": {
                    name: {"sha256": digest}
                    for name, digest in output_hashes.items()
                },
            },
        )
        manifest_path = staging / MANIFEST_NAME
        _write_json(
            manifest_path,
            {
                "schema_version": 1,
                "run_id": run_id,
                "artifacts": {
                    **{
                        name: {"sha256": digest}
                        for name, digest in output_hashes.items()
                    },
                    PROVENANCE_NAME: {
                        "sha256": hash_file(provenance_path)
                    },
                },
            },
        )
        artifact_names = (
            GROUPS_NAME,
            MEMBERS_NAME,
            RELATIONSHIPS_NAME,
            REPRESENTATIVES_NAME,
            RECONCILIATION_NAME,
            SUMMARY_NAME,
            PROVENANCE_NAME,
            MANIFEST_NAME,
        )
        verified = publisher.verify(artifact_names)
        package = publisher.promote()

    return {
        "output_dir": str(package.output_dir),
        "run_id": run_id,
        "input_package_run_id": input_run_id,
        "candidate_count": len(population),
        "verified_edge_count": len(edges),
        "relationship_count": len(relationships),
        "group_count": len(groups),
        "representative_count": len(assignments),
        "reconciliation_identity_sha256": (
            reconciliation.reconciliation_identity_sha256
        ),
        "artifacts": tuple(record.name for record in verified),
    }
