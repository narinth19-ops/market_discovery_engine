from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Mapping

from src.research.candidate.canonical import canonical_candidate_name
from src.research.candidate.parser import CandidateParser
from src.research.provenance.canonical import compute_research_run_id
from src.research.reporting.immutable_research_publication import (
    ImmutableResearchPublisher,
    hash_file,
)


LINEAGE_NAME = "formal_implication_lineage.csv"
SUMMARY_NAME = "formal_implication_summary.json"
PROVENANCE_NAME = "provenance.json"
MANIFEST_NAME = "manifest.json"
LINEAGE_CONTRACT_VERSION = 1
LINEAGE_COLUMNS = (
    "edge_identity_hash",
    "child_candidate",
    "parent_candidate",
    "explanation",
    "implication_direction",
    "proof_template",
    "formal_package_identity",
    "lineage_identity_sha256",
)


def _require_sha256(value: object, field_name: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a SHA-256 identity")
    digest = value.removeprefix("sha256:")
    if (
        not value.startswith("sha256:")
        or len(digest) != 64
        or any(character not in "0123456789abcdef" for character in digest)
    ):
        raise ValueError(f"{field_name} must be a SHA-256 identity")
    return value


def _read_json(path: Path) -> dict[str, object]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path.name} must contain a JSON object")
    return value


def _verify_formal_manifest(path: Path) -> tuple[str, int]:
    manifest = _read_json(path)
    identity = manifest.get("identity")
    package_identity = _require_sha256(
        manifest.get("package_identity"),
        "formal_package_identity",
    )
    if (
        not isinstance(identity, dict)
        or compute_research_run_id(identity) != package_identity
    ):
        raise ValueError("formal package identity mismatch")
    artifacts = identity.get("artifacts")
    if not isinstance(artifacts, dict):
        raise ValueError("formal manifest has no artifact inventory")
    for name, record in artifacts.items():
        if (
            not isinstance(name, str)
            or not isinstance(record, dict)
            or not isinstance(record.get("sha256"), str)
        ):
            raise ValueError("invalid formal artifact record")
        artifact = path.parent / name
        if (
            not artifact.is_file()
            or hash_file(artifact) != record["sha256"]
        ):
            raise ValueError(f"formal artifact hash mismatch: {name}")
    counts = identity.get("classification_counts")
    if (
        not isinstance(counts, dict)
        or isinstance(counts.get("formal_implication"), bool)
        or not isinstance(counts.get("formal_implication"), int)
        or counts["formal_implication"] < 0
    ):
        raise ValueError("formal implication count is invalid")
    return package_identity, counts["formal_implication"]


def _verify_exact_zero_source(
    *,
    summary_path: Path,
    manifest_path: Path,
) -> tuple[str, str]:
    manifest = _read_json(manifest_path)
    run_id = _require_sha256(
        manifest.get("run_id"),
        "exact_zero_run_id",
    )
    artifacts = manifest.get("artifacts")
    record = (
        artifacts.get(summary_path.name)
        if isinstance(artifacts, dict)
        else None
    )
    summary_sha256 = hash_file(summary_path)
    if (
        not isinstance(record, dict)
        or record.get("sha256") != summary_sha256
    ):
        raise ValueError("Exact-Zero summary hash mismatch")
    return run_id, summary_sha256


def _canonical_candidate(value: object) -> tuple[str, dict[str, str]]:
    if not isinstance(value, str):
        raise ValueError("invalid canonical candidate")
    parser = CandidateParser()
    try:
        predicates = parser.parse(value)
    except (TypeError, ValueError) as error:
        raise ValueError("invalid canonical candidate") from error
    if canonical_candidate_name(predicates) != value:
        raise ValueError("invalid canonical candidate")
    return value, predicates


def _proof_template(
    *,
    removed_property: str,
    removed_value: str,
    parent_predicates: Mapping[str, str],
) -> str | None:
    if (
        removed_property == "pdh_distance_bucket"
        and removed_value == "below"
        and parent_predicates.get("pdl_distance_bucket") == "below"
    ):
        return "T1"
    if (
        removed_property == "pdl_distance_bucket"
        and removed_value == "above"
        and parent_predicates.get("pdh_distance_bucket") == "above"
    ):
        return "T2"
    return None


def _implication_direction(child: str, parent: str) -> str:
    candidate_a, candidate_b = sorted((child, parent))
    return (
        "candidate_a_to_candidate_b"
        if parent == candidate_a
        else "candidate_b_to_candidate_a"
    )


def _load_lineage(
    *,
    summary_path: Path,
    formal_package_identity: str,
    expected_count: int,
) -> tuple[dict[str, str], ...]:
    with summary_path.open(newline="", encoding="utf-8") as source:
        rows = list(csv.DictReader(source))
    required = {
        "edge_identity_hash",
        "child_candidate",
        "parent_candidate",
        "removed_property",
        "removed_property_value",
    }
    if not rows or not required <= set(rows[0]):
        raise ValueError("Exact-Zero summary schema mismatch")

    lineage: list[dict[str, str]] = []
    seen_edges: set[str] = set()
    seen_lineage: set[str] = set()
    for row in rows:
        edge_identity = _require_sha256(
            row["edge_identity_hash"],
            "edge_identity_hash",
        )
        if edge_identity in seen_edges:
            raise ValueError("duplicate Exact-Zero edge identity")
        seen_edges.add(edge_identity)
        child, child_predicates = _canonical_candidate(
            row["child_candidate"]
        )
        parent, parent_predicates = _canonical_candidate(
            row["parent_candidate"]
        )
        if child == parent:
            raise ValueError("ambiguous Exact-Zero edge mapping")
        removed_property = row["removed_property"]
        removed_value = row["removed_property_value"]
        expected_child_predicates = dict(parent_predicates)
        if (
            not removed_property
            or not removed_value
            or removed_property in expected_child_predicates
        ):
            raise ValueError("ambiguous Exact-Zero edge mapping")
        expected_child_predicates[removed_property] = removed_value
        if child_predicates != expected_child_predicates:
            raise ValueError("orphan Exact-Zero edge mapping")
        template = _proof_template(
            removed_property=removed_property,
            removed_value=removed_value,
            parent_predicates=parent_predicates,
        )
        if template is None:
            continue
        direction = _implication_direction(child, parent)
        identity = compute_research_run_id(
            {
                "edge_identity_hash": edge_identity,
                "explanation": "Formal implication",
                "implication_direction": direction,
                "proof_template": template,
                "formal_package_identity": formal_package_identity,
                "lineage_contract_version": LINEAGE_CONTRACT_VERSION,
            }
        )
        if identity in seen_lineage:
            raise ValueError("duplicate formal lineage identity")
        seen_lineage.add(identity)
        lineage.append(
            {
                "edge_identity_hash": edge_identity,
                "child_candidate": child,
                "parent_candidate": parent,
                "explanation": "Formal implication",
                "implication_direction": direction,
                "proof_template": template,
                "formal_package_identity": formal_package_identity,
                "lineage_identity_sha256": identity,
            }
        )

    ordered = tuple(
        sorted(lineage, key=lambda row: row["edge_identity_hash"])
    )
    if len(ordered) != expected_count:
        raise ValueError(
            "formal accounting mismatch: "
            f"expected {expected_count}, observed {len(ordered)}"
        )
    return ordered


def _write_json(path: Path, value: object) -> None:
    path.write_text(
        json.dumps(value, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def publish_formal_implication_lineage(
    *,
    formal_manifest_path: str | Path,
    exact_zero_summary_path: str | Path,
    exact_zero_manifest_path: str | Path,
    output_dir: str | Path,
) -> dict[str, object]:
    formal_manifest_path = Path(formal_manifest_path)
    exact_zero_summary_path = Path(exact_zero_summary_path)
    exact_zero_manifest_path = Path(exact_zero_manifest_path)
    output_dir = Path(output_dir)

    formal_package_identity, expected_count = _verify_formal_manifest(
        formal_manifest_path
    )
    exact_zero_run_id, exact_zero_summary_sha256 = (
        _verify_exact_zero_source(
            summary_path=exact_zero_summary_path,
            manifest_path=exact_zero_manifest_path,
        )
    )
    lineage = _load_lineage(
        summary_path=exact_zero_summary_path,
        formal_package_identity=formal_package_identity,
        expected_count=expected_count,
    )
    unique_edges = {row["edge_identity_hash"] for row in lineage}
    if len(unique_edges) != len(lineage):
        raise ValueError("duplicate formal edge/proof combination")

    identity = {
        "schema_version": 1,
        "workflow": {
            "name": "formal_implication_lineage_publication",
            "version": 1,
        },
        "inputs": {
            "formal_package_identity": formal_package_identity,
            "exact_zero_run_id": exact_zero_run_id,
            "exact_zero_summary_sha256": (
                "sha256:" + exact_zero_summary_sha256
            ),
        },
        "parameters": {
            "lineage_contract_version": LINEAGE_CONTRACT_VERSION,
            "expected_formal_implication_count": expected_count,
            "proof_templates": ["T1", "T2"],
        },
    }
    run_id = compute_research_run_id(identity)

    publisher = ImmutableResearchPublisher(output_dir)
    with publisher as staging:
        lineage_path = staging / LINEAGE_NAME
        with lineage_path.open(
            "w",
            newline="",
            encoding="utf-8",
        ) as output:
            writer = csv.DictWriter(
                output,
                fieldnames=LINEAGE_COLUMNS,
                lineterminator="\n",
            )
            writer.writeheader()
            writer.writerows(lineage)

        summary = {
            "schema_version": 1,
            "formal_package_identity": formal_package_identity,
            "expected_formal_implication_count": expected_count,
            "published_lineage_count": len(lineage),
            "unique_edge_count": len(unique_edges),
            "proof_template_counts": {
                template: sum(
                    row["proof_template"] == template
                    for row in lineage
                )
                for template in ("T1", "T2")
            },
            "reconciled": (
                len(lineage) == expected_count == len(unique_edges)
            ),
        }
        summary_path = staging / SUMMARY_NAME
        _write_json(summary_path, summary)

        output_hashes = {
            LINEAGE_NAME: hash_file(lineage_path),
            SUMMARY_NAME: hash_file(summary_path),
        }
        provenance = {
            "schema_version": 1,
            "run_id": run_id,
            "identity": identity,
            "outputs": {
                name: {"sha256": digest}
                for name, digest in sorted(output_hashes.items())
            },
        }
        provenance_path = staging / PROVENANCE_NAME
        _write_json(provenance_path, provenance)
        manifest = {
            "schema_version": 1,
            "run_id": run_id,
            "artifacts": {
                **{
                    name: {"sha256": digest}
                    for name, digest in sorted(output_hashes.items())
                },
                PROVENANCE_NAME: {
                    "sha256": hash_file(provenance_path)
                },
            },
        }
        _write_json(staging / MANIFEST_NAME, manifest)
        verified = publisher.verify(
            (
                LINEAGE_NAME,
                SUMMARY_NAME,
                PROVENANCE_NAME,
                MANIFEST_NAME,
            )
        )
        package = publisher.promote()

    return {
        "output_dir": str(package.output_dir),
        "run_id": run_id,
        "lineage_count": len(lineage),
        "artifacts": tuple(record.name for record in verified),
    }
