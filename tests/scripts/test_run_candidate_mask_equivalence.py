from __future__ import annotations

import csv
import hashlib
import json
from dataclasses import replace
from pathlib import Path

import pytest

from scripts.run_candidate_mask_equivalence import run
from src.research.analysis.candidate_mask_equivalence_reconciler import (
    CandidateMaskEquivalenceReconciler,
)
from src.research.provenance.canonical import compute_research_run_id


def _sha(character: str) -> str:
    return f"sha256:{character * 64}"


def _write_json(path: Path, value: object) -> None:
    path.write_text(
        json.dumps(value, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _write_csv(
    path: Path,
    rows: list[dict[str, object]],
) -> None:
    with path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=tuple(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _input_package(tmp_path: Path) -> Path:
    package = tmp_path / "input"
    package.mkdir(parents=True)
    candidates = tuple(
        f"atr_regime=high__session={name}"
        for name in ("A", "B", "C")
    )
    population_identity = compute_research_run_id(
        {
            "contract_version": 1,
            "candidate_population": list(candidates),
        }
    )
    partitions = ((2024, _sha("1")),)
    sources = tuple(sorted((_sha("2"), _sha("3"))))
    universe_preimage = {
        "contract_version": 1,
        "candidate_population_identity_sha256": population_identity,
        "observation_partitions": [
            {"year": year, "sha256": identity}
            for year, identity in partitions
        ],
        "boundary_identity_sha256": _sha("4"),
        "feature_contract_identity_sha256": _sha("5"),
        "candidate_contract_identity_sha256": _sha("6"),
        "source_run_ids": list(sources),
    }
    universe_identity = compute_research_run_id(universe_preimage)

    population_path = (
        package / "candidate_mask_equivalence_input_population.csv"
    )
    _write_csv(
        population_path,
        [{"candidate": candidate} for candidate in candidates],
    )
    edge_rows = [
        {
            "edge_identity_sha256": _sha(identity),
            "candidate_a": candidate_a,
            "candidate_b": candidate_b,
            "scientific_universe_identity_sha256": universe_identity,
            "annual_mask_identities": json.dumps(
                [[2024, _sha(mask)]],
                separators=(",", ":"),
            ),
            "evidence_run_id": _sha("2"),
            "evidence_complete": "True",
            "contract_version": "1",
        }
        for identity, candidate_a, candidate_b, mask in (
            ("7", candidates[0], candidates[1], "8"),
            ("9", candidates[1], candidates[2], "a"),
        )
    ]
    edges_path = package / "candidate_mask_equivalence_input_edges.csv"
    _write_csv(edges_path, edge_rows)

    relationship_rows: list[dict[str, object]] = []
    for edge, explanation, direction, evidence in (
        (
            edge_rows[0],
            "Formal implication",
            "candidate_a_to_candidate_b",
            (_sha("b"),),
        ),
        (
            edge_rows[1],
            "Empirical implication",
            "candidate_a_to_candidate_b",
            (_sha("c"),),
        ),
        (
            edge_rows[1],
            "Contextual non-binding",
            "not_applicable",
            (_sha("d"),),
        ),
    ):
        relationship_identity = compute_research_run_id(
            {
                "contract_version": 1,
                "edge_identity_sha256": edge[
                    "edge_identity_sha256"
                ],
                "candidate_a": edge["candidate_a"],
                "candidate_b": edge["candidate_b"],
                "explanation": explanation,
                "implication_direction": direction,
                "evidence_run_ids": list(evidence),
            }
        )
        relationship_rows.append(
            {
                "relationship_identity_sha256": (
                    relationship_identity
                ),
                "edge_identity_sha256": edge[
                    "edge_identity_sha256"
                ],
                "candidate_a": edge["candidate_a"],
                "candidate_b": edge["candidate_b"],
                "explanation": explanation,
                "implication_direction": direction,
                "evidence_run_ids": json.dumps(
                    evidence,
                    separators=(",", ":"),
                ),
            }
        )
    relationship_rows.sort(
        key=lambda row: str(row["relationship_identity_sha256"])
    )
    relationships_path = (
        package / "candidate_mask_equivalence_input_relationships.csv"
    )
    _write_csv(relationships_path, relationship_rows)

    universe_path = (
        package / "candidate_mask_equivalence_input_universe.json"
    )
    _write_json(
        universe_path,
        {
            "universe_identity_sha256": universe_identity,
            "candidate_population_identity_sha256": population_identity,
            "observation_partitions": partitions,
            "boundary_identity_sha256": _sha("4"),
            "feature_contract_identity_sha256": _sha("5"),
            "candidate_contract_identity_sha256": _sha("6"),
            "source_run_ids": sources,
            "contract_version": 1,
        },
    )
    summary_path = (
        package / "candidate_mask_equivalence_input_summary.json"
    )
    scientific_paths = (
        population_path,
        edges_path,
        relationships_path,
        universe_path,
        summary_path,
    )
    input_identity = {
        "workflow": {
            "name": "candidate_mask_equivalence_input_package",
            "version": 1,
        },
        "scientific_universe_identity_sha256": universe_identity,
    }
    package_run_id = compute_research_run_id(input_identity)
    _write_json(
        summary_path,
        {
            "schema_version": 1,
            "package_run_id": package_run_id,
            "population_count": 3,
            "edge_count": 2,
            "relationship_count": 3,
            "relationship_counts": {
                "Contextual non-binding": 1,
                "Empirical implication": 1,
                "Formal implication": 1,
            },
            "orphan_edge_count": 0,
            "orphan_relationship_count": 0,
            "reconciled": True,
        },
    )
    outputs = {
        path.name: {"sha256": _digest(path)}
        for path in scientific_paths
    }
    provenance_path = package / "provenance.json"
    _write_json(
        provenance_path,
        {
            "schema_version": 1,
            "run_id": package_run_id,
            "identity": input_identity,
            "outputs": outputs,
        },
    )
    manifest_path = package / "manifest.json"
    _write_json(
        manifest_path,
        {
            "schema_version": 1,
            "run_id": package_run_id,
            "artifacts": {
                **outputs,
                provenance_path.name: {
                    "sha256": _digest(provenance_path)
                },
            },
        },
    )
    return package


def test_run_publishes_reconciled_equivalence_package(
    tmp_path: Path,
) -> None:
    result = run(
        input_package_dir=_input_package(tmp_path),
        output_dir=tmp_path / "output",
        expected_population_count=3,
        expected_edge_count=2,
        expected_relationship_count=3,
    )
    output = Path(result["output_dir"])
    summary = json.loads(
        (
            output / "candidate_mask_equivalence_summary.json"
        ).read_text()
    )
    reconciliation = json.loads(
        (
            output / "candidate_mask_equivalence_reconciliation.json"
        ).read_text()
    )

    assert result["candidate_count"] == 3
    assert result["verified_edge_count"] == 2
    assert result["relationship_count"] == 3
    assert result["group_count"] == 1
    assert result["representative_count"] == 1
    assert summary["reconciled"] is True
    assert summary["candidate_count"] == 3
    assert summary["member_count"] == 3
    assert reconciliation["reconciled"] is True
    assert sorted(path.name for path in output.iterdir()) == [
        "candidate_mask_equivalence_groups.csv",
        "candidate_mask_equivalence_members.csv",
        "candidate_mask_equivalence_reconciliation.json",
        "candidate_mask_equivalence_relationships.csv",
        "candidate_mask_equivalence_representatives.csv",
        "candidate_mask_equivalence_summary.json",
        "manifest.json",
        "provenance.json",
    ]


def test_run_rejects_invalid_frozen_package(tmp_path: Path) -> None:
    package = _input_package(tmp_path)
    with (
        package / "candidate_mask_equivalence_input_population.csv"
    ).open("a", encoding="utf-8") as output:
        output.write("atr_regime=high__session=Z\n")

    with pytest.raises(ValueError, match="input package hash mismatch"):
        run(
            input_package_dir=package,
            output_dir=tmp_path / "output",
            expected_population_count=3,
            expected_edge_count=2,
            expected_relationship_count=3,
        )
    assert not (tmp_path / "output").exists()


class _FailedReconciler:
    def reconcile(self, **kwargs):
        result = CandidateMaskEquivalenceReconciler().reconcile(
            **kwargs
        )
        return replace(result, reconciled=False)


def test_run_aborts_before_publication_when_reconciliation_fails(
    tmp_path: Path,
) -> None:
    with pytest.raises(ValueError, match="reconciliation failed"):
        run(
            input_package_dir=_input_package(tmp_path),
            output_dir=tmp_path / "output",
            expected_population_count=3,
            expected_edge_count=2,
            expected_relationship_count=3,
            reconciler=_FailedReconciler(),
        )
    assert not (tmp_path / "output").exists()


def test_run_is_byte_deterministic(tmp_path: Path) -> None:
    package = _input_package(tmp_path)
    first = run(
        input_package_dir=package,
        output_dir=tmp_path / "first",
        expected_population_count=3,
        expected_edge_count=2,
        expected_relationship_count=3,
    )
    second = run(
        input_package_dir=package,
        output_dir=tmp_path / "second",
        expected_population_count=3,
        expected_edge_count=2,
        expected_relationship_count=3,
    )

    for name in first["artifacts"]:
        assert (Path(first["output_dir"]) / name).read_bytes() == (
            Path(second["output_dir"]) / name
        ).read_bytes()
    assert first["run_id"] == second["run_id"]


def test_run_rejects_duplicate_publication(tmp_path: Path) -> None:
    package = _input_package(tmp_path)
    output = tmp_path / "output"
    run(
        input_package_dir=package,
        output_dir=output,
        expected_population_count=3,
        expected_edge_count=2,
        expected_relationship_count=3,
    )

    with pytest.raises(FileExistsError, match="immutable output"):
        run(
            input_package_dir=package,
            output_dir=output,
            expected_population_count=3,
            expected_edge_count=2,
            expected_relationship_count=3,
        )
