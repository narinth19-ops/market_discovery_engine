from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import pytest

from src.research.provenance.canonical import compute_research_run_id
from src.research.reporting.candidate_mask_equivalence_input_package import (
    CandidateMaskEquivalenceInputPackageBuilder,
    FrozenEquivalenceInputPaths,
)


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


def _fixture(tmp_path: Path) -> FrozenEquivalenceInputPaths:
    tmp_path.mkdir(parents=True)
    a = "atr_regime=high__session=A"
    b = "atr_regime=high__session=B"
    c = "atr_regime=high__session=C"

    lattice = tmp_path / "parent_evidence_lattice.csv"
    _write_csv(
        lattice,
        [
            {"child_candidate": b, "parent_candidate": a},
            {"child_candidate": c, "parent_candidate": a},
        ],
    )
    parent_provenance = tmp_path / "parent_provenance.json"
    _write_json(
        parent_provenance,
        {
            "run_id": _sha("1"),
            "outputs": {
                lattice.name: {"sha256": _digest(lattice)}
            },
        },
    )

    exact_summary = tmp_path / "exact_summary.csv"
    edges = [
        {
            "edge_identity_hash": _sha("2"),
            "child_candidate": b,
            "parent_candidate": a,
            "all_years_identical": "True",
            "evidence_status": "Completed",
        },
        {
            "edge_identity_hash": _sha("3"),
            "child_candidate": c,
            "parent_candidate": a,
            "all_years_identical": "True",
            "evidence_status": "Completed",
        },
    ]
    _write_csv(exact_summary, edges)
    exact_details = tmp_path / "exact_details.csv"
    _write_csv(
        exact_details,
        [
            {
                "edge_identity_hash": edge["edge_identity_hash"],
                "test_year": year,
                "child_mask_sha256": _sha(
                    str(index + year - 2023)
                ),
                "parent_mask_sha256": _sha(
                    str(index + year - 2023)
                ),
                "masks_identical": "True",
                "evidence_status": "Completed",
            }
            for index, edge in enumerate(edges, start=4)
            for year in (2024, 2025)
        ],
    )
    exact_identity = {
        "inputs": {
            "observation_partitions": [
                {"year": 2023, "sha256": "6" * 64},
                {"year": 2024, "sha256": "7" * 64},
                {"year": 2025, "sha256": "8" * 64},
            ],
            "parent_folds": {"sha256": "9" * 64},
            "architecture_manifest": {"sha256": "a" * 64},
            "candidate_config": {"sha256": "b" * 64},
        }
    }
    exact_provenance = tmp_path / "exact_provenance.json"
    _write_json(
        exact_provenance,
        {
            "run_id": _sha("c"),
            "identity": exact_identity,
        },
    )
    exact_manifest = tmp_path / "exact_manifest.json"
    _write_json(
        exact_manifest,
        {
            "run_id": _sha("c"),
            "artifacts": {
                exact_summary.name: {"sha256": _digest(exact_summary)},
                exact_details.name: {"sha256": _digest(exact_details)},
                exact_provenance.name: {
                    "sha256": _digest(exact_provenance)
                },
            },
        },
    )

    formal_lineage = tmp_path / "formal_lineage.csv"
    _write_csv(
        formal_lineage,
        [
            {
                "edge_identity_hash": _sha("2"),
                "child_candidate": b,
                "parent_candidate": a,
                "explanation": "Formal implication",
                "implication_direction": "candidate_a_to_candidate_b",
                "proof_template": "T1",
                "formal_package_identity": _sha("d"),
                "lineage_identity_sha256": _sha("e"),
            }
        ],
    )
    formal_provenance = tmp_path / "formal_provenance.json"
    _write_json(
        formal_provenance,
        {
            "run_id": _sha("f"),
            "outputs": {
                formal_lineage.name: {
                    "sha256": _digest(formal_lineage)
                }
            },
        },
    )
    formal_manifest = tmp_path / "formal_manifest.json"
    _write_json(
        formal_manifest,
        {
            "run_id": _sha("f"),
            "artifacts": {
                formal_lineage.name: {
                    "sha256": _digest(formal_lineage)
                },
                formal_provenance.name: {
                    "sha256": _digest(formal_provenance)
                },
            },
        },
    )

    empirical = tmp_path / "empirical.csv"
    _write_csv(
        empirical,
        [
            {
                "edge_identity_hash": _sha("3"),
                "child_candidate": c,
                "parent_candidate": a,
                "dependence_class": "strong empirical dependence",
            }
        ],
    )
    empirical_identity = {
        "artifacts": {
            empirical.name: {"sha256": _digest(empirical)}
        }
    }
    empirical_manifest = tmp_path / "empirical_manifest.json"
    _write_json(
        empirical_manifest,
        {
            "identity": empirical_identity,
            "package_identity": compute_research_run_id(
                empirical_identity
            ),
        },
    )

    contextual = tmp_path / "contextual.csv"
    _write_csv(
        contextual,
        [
            {
                "edge_identity_hash": _sha("3"),
                "mechanism": "Contextual non-binding",
                "mechanism_identified": "True",
            }
        ],
    )
    contextual_provenance = tmp_path / "contextual_provenance.json"
    _write_json(
        contextual_provenance,
        {
            "run_id": _sha("1"),
            "outputs": {
                contextual.name: {"sha256": _digest(contextual)}
            },
        },
    )
    return FrozenEquivalenceInputPaths(
        parent_lattice=lattice,
        parent_provenance=parent_provenance,
        exact_zero_summary=exact_summary,
        exact_zero_details=exact_details,
        exact_zero_provenance=exact_provenance,
        exact_zero_manifest=exact_manifest,
        formal_lineage=formal_lineage,
        formal_provenance=formal_provenance,
        formal_manifest=formal_manifest,
        empirical_inventory=empirical,
        empirical_manifest=empirical_manifest,
        contextual_classification=contextual,
        contextual_provenance=contextual_provenance,
    )


def _build(tmp_path: Path, name: str = "first") -> dict[str, object]:
    paths = _fixture(tmp_path / name)
    return CandidateMaskEquivalenceInputPackageBuilder().build(
        inputs=paths,
        output_dir=tmp_path / f"{name}-output",
        expected_population_count=3,
        expected_edge_count=2,
        expected_relationship_counts={
            "Formal implication": 1,
            "Empirical implication": 1,
            "Contextual non-binding": 1,
        },
    )


def test_builds_complete_frozen_equivalence_input_package(
    tmp_path: Path,
) -> None:
    result = _build(tmp_path)
    output = Path(result["output_dir"])
    summary = json.loads(
        (
            output / "candidate_mask_equivalence_input_summary.json"
        ).read_text()
    )
    universe = json.loads(
        (
            output / "candidate_mask_equivalence_input_universe.json"
        ).read_text()
    )
    with (
        output / "candidate_mask_equivalence_input_population.csv"
    ).open(newline="", encoding="utf-8") as source:
        population = list(csv.DictReader(source))
    with (
        output / "candidate_mask_equivalence_input_edges.csv"
    ).open(newline="", encoding="utf-8") as source:
        edges = list(csv.DictReader(source))
    with (
        output / "candidate_mask_equivalence_input_relationships.csv"
    ).open(newline="", encoding="utf-8") as source:
        relationships = list(csv.DictReader(source))

    assert len(population) == 3
    assert len(edges) == 2
    assert len(relationships) == 3
    assert summary["population_count"] == 3
    assert summary["edge_count"] == 2
    assert summary["relationship_count"] == 3
    assert summary["relationship_counts"] == {
        "Contextual non-binding": 1,
        "Empirical implication": 1,
        "Formal implication": 1,
    }
    assert summary["reconciled"] is True
    assert universe["universe_identity_sha256"] == result[
        "universe_identity_sha256"
    ]
    assert population == sorted(
        population,
        key=lambda row: row["candidate"],
    )
    assert edges == sorted(
        edges,
        key=lambda row: row["edge_identity_sha256"],
    )
    assert relationships == sorted(
        relationships,
        key=lambda row: row["relationship_identity_sha256"],
    )


def test_package_publication_is_byte_deterministic(
    tmp_path: Path,
) -> None:
    first = _build(tmp_path, "first")
    second = _build(tmp_path, "second")
    first_dir = Path(first["output_dir"])
    second_dir = Path(second["output_dir"])

    for name in first["artifacts"]:
        assert (first_dir / name).read_bytes() == (
            second_dir / name
        ).read_bytes()
    assert first["package_run_id"] == second["package_run_id"]


def test_rejects_duplicate_verified_edge(tmp_path: Path) -> None:
    paths = _fixture(tmp_path / "duplicate")
    rows = list(
        csv.DictReader(
            paths.exact_zero_summary.open(
                newline="",
                encoding="utf-8",
            )
        )
    )
    rows.append(dict(rows[0]))
    _write_csv(paths.exact_zero_summary, rows)
    manifest = json.loads(paths.exact_zero_manifest.read_text())
    manifest["artifacts"][paths.exact_zero_summary.name][
        "sha256"
    ] = _digest(paths.exact_zero_summary)
    _write_json(paths.exact_zero_manifest, manifest)

    with pytest.raises(ValueError, match="duplicate verified edge"):
        CandidateMaskEquivalenceInputPackageBuilder().build(
            inputs=paths,
            output_dir=tmp_path / "output",
            expected_population_count=3,
            expected_edge_count=2,
            expected_relationship_counts={
                "Formal implication": 1,
                "Empirical implication": 1,
                "Contextual non-binding": 1,
            },
        )


def test_rejects_duplicate_relationship(tmp_path: Path) -> None:
    paths = _fixture(tmp_path / "duplicate-relationship")
    rows = list(
        csv.DictReader(
            paths.formal_lineage.open(
                newline="",
                encoding="utf-8",
            )
        )
    )
    rows.append(dict(rows[0]))
    _write_csv(paths.formal_lineage, rows)
    provenance = json.loads(paths.formal_provenance.read_text())
    provenance["outputs"][paths.formal_lineage.name][
        "sha256"
    ] = _digest(paths.formal_lineage)
    _write_json(paths.formal_provenance, provenance)
    manifest = json.loads(paths.formal_manifest.read_text())
    manifest["artifacts"][paths.formal_lineage.name][
        "sha256"
    ] = _digest(paths.formal_lineage)
    manifest["artifacts"][paths.formal_provenance.name][
        "sha256"
    ] = _digest(paths.formal_provenance)
    _write_json(paths.formal_manifest, manifest)

    with pytest.raises(ValueError, match="duplicate relationship identity"):
        CandidateMaskEquivalenceInputPackageBuilder().build(
            inputs=paths,
            output_dir=tmp_path / "output",
            expected_population_count=3,
            expected_edge_count=2,
            expected_relationship_counts={
                "Formal implication": 2,
                "Empirical implication": 1,
                "Contextual non-binding": 1,
            },
        )


def test_rejects_orphan_relationship(tmp_path: Path) -> None:
    paths = _fixture(tmp_path / "orphan-relationship")
    rows = list(
        csv.DictReader(
            paths.contextual_classification.open(
                newline="",
                encoding="utf-8",
            )
        )
    )
    rows[0]["edge_identity_hash"] = _sha("9")
    _write_csv(paths.contextual_classification, rows)
    provenance = json.loads(paths.contextual_provenance.read_text())
    provenance["outputs"][paths.contextual_classification.name][
        "sha256"
    ] = _digest(paths.contextual_classification)
    _write_json(paths.contextual_provenance, provenance)

    with pytest.raises(ValueError, match="orphan relationship"):
        CandidateMaskEquivalenceInputPackageBuilder().build(
            inputs=paths,
            output_dir=tmp_path / "output",
            expected_population_count=3,
            expected_edge_count=2,
            expected_relationship_counts={
                "Formal implication": 1,
                "Empirical implication": 1,
                "Contextual non-binding": 1,
            },
        )


def test_rejects_edge_endpoint_outside_population(
    tmp_path: Path,
) -> None:
    paths = _fixture(tmp_path / "orphan-edge")
    rows = list(
        csv.DictReader(
            paths.exact_zero_summary.open(
                newline="",
                encoding="utf-8",
            )
        )
    )
    rows[0]["child_candidate"] = "atr_regime=high__session=Z"
    _write_csv(paths.exact_zero_summary, rows)
    manifest = json.loads(paths.exact_zero_manifest.read_text())
    manifest["artifacts"][paths.exact_zero_summary.name][
        "sha256"
    ] = _digest(paths.exact_zero_summary)
    _write_json(paths.exact_zero_manifest, manifest)

    with pytest.raises(ValueError, match="outside candidate population"):
        CandidateMaskEquivalenceInputPackageBuilder().build(
            inputs=paths,
            output_dir=tmp_path / "output",
            expected_population_count=3,
            expected_edge_count=2,
            expected_relationship_counts={
                "Formal implication": 1,
                "Empirical implication": 1,
                "Contextual non-binding": 1,
            },
        )
