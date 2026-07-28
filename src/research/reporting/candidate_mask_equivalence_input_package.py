from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Mapping

from src.research.analysis.candidate_mask_equivalence_domain import (
    CandidateMaskEquivalenceEdge,
    CandidateMaskEquivalenceRelationship,
    CandidateScientificUniverseIdentity,
)
from src.research.candidate.canonical import canonical_candidate_name
from src.research.candidate.parser import CandidateParser
from src.research.provenance.canonical import compute_research_run_id
from src.research.reporting.immutable_research_publication import (
    ImmutableResearchPublisher,
    hash_file,
)


POPULATION_NAME = "candidate_mask_equivalence_input_population.csv"
EDGES_NAME = "candidate_mask_equivalence_input_edges.csv"
RELATIONSHIPS_NAME = (
    "candidate_mask_equivalence_input_relationships.csv"
)
UNIVERSE_NAME = "candidate_mask_equivalence_input_universe.json"
SUMMARY_NAME = "candidate_mask_equivalence_input_summary.json"
PROVENANCE_NAME = "provenance.json"
MANIFEST_NAME = "manifest.json"
PACKAGE_CONTRACT_VERSION = 1


@dataclass(frozen=True)
class FrozenEquivalenceInputPaths:
    parent_lattice: Path
    parent_provenance: Path
    exact_zero_summary: Path
    exact_zero_details: Path
    exact_zero_provenance: Path
    exact_zero_manifest: Path
    formal_lineage: Path
    formal_provenance: Path
    formal_manifest: Path
    empirical_inventory: Path
    empirical_manifest: Path
    contextual_classification: Path
    contextual_provenance: Path

    def __post_init__(self) -> None:
        for name, value in vars(self).items():
            if not isinstance(value, Path):
                object.__setattr__(self, name, Path(value))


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


def _prefixed_sha256(value: object, field_name: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a SHA-256 digest")
    return _require_sha256(
        value if value.startswith("sha256:") else f"sha256:{value}",
        field_name,
    )


def _read_json(path: Path) -> dict[str, object]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path.name} must contain a JSON object")
    return value


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def _verify_output(
    *,
    document: Mapping[str, object],
    path: Path,
) -> None:
    outputs = document.get("outputs")
    record = outputs.get(path.name) if isinstance(outputs, dict) else None
    if (
        not isinstance(record, dict)
        or record.get("sha256") != hash_file(path)
    ):
        raise ValueError(f"frozen output hash mismatch: {path.name}")


def _verify_manifest_artifact(
    *,
    manifest: Mapping[str, object],
    path: Path,
) -> None:
    artifacts = manifest.get("artifacts")
    record = (
        artifacts.get(path.name)
        if isinstance(artifacts, dict)
        else None
    )
    if (
        not isinstance(record, dict)
        or record.get("sha256") != hash_file(path)
    ):
        raise ValueError(f"frozen artifact hash mismatch: {path.name}")


def _canonical_candidate(value: object) -> str:
    if not isinstance(value, str):
        raise ValueError("invalid canonical candidate")
    try:
        parsed = CandidateParser().parse(value)
    except (TypeError, ValueError) as error:
        raise ValueError("invalid canonical candidate") from error
    if canonical_candidate_name(parsed) != value:
        raise ValueError("invalid canonical candidate")
    return value


def _candidate_pair(child: str, parent: str) -> tuple[str, str]:
    if child == parent:
        raise ValueError("equivalence edge endpoints must differ")
    return tuple(sorted((child, parent)))  # type: ignore[return-value]


def _direction_from_parent(
    *,
    candidate_a: str,
    parent_candidate: str,
) -> str:
    return (
        "candidate_a_to_candidate_b"
        if parent_candidate == candidate_a
        else "candidate_b_to_candidate_a"
    )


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


class CandidateMaskEquivalenceInputPackageBuilder:
    """Publish frozen scientific inputs without executing equivalence."""

    def build(
        self,
        *,
        inputs: FrozenEquivalenceInputPaths,
        output_dir: str | Path,
        expected_population_count: int = 1953,
        expected_edge_count: int = 203,
        expected_relationship_counts: Mapping[str, int] | None = None,
    ) -> dict[str, object]:
        expected_relationship_counts = (
            dict(expected_relationship_counts)
            if expected_relationship_counts is not None
            else {
                "Formal implication": 102,
                "Empirical implication": 101,
                "Contextual non-binding": 101,
            }
        )
        source = self._verify_sources(inputs)
        population, population_identity = self._load_population(
            inputs.parent_lattice,
            expected_count=expected_population_count,
        )
        universe = self._build_universe(
            exact_provenance=source["exact_provenance"],
            population_identity=population_identity,
            source_run_ids=(
                source["parent_run_id"],
                source["exact_run_id"],
                source["formal_package_identity"],
                source["empirical_package_identity"],
                source["contextual_run_id"],
            ),
        )
        edges, edge_sources = self._load_edges(
            summary_path=inputs.exact_zero_summary,
            details_path=inputs.exact_zero_details,
            population=frozenset(population),
            universe=universe,
            evidence_run_id=source["exact_run_id"],
            expected_count=expected_edge_count,
        )
        relationships = self._load_relationships(
            inputs=inputs,
            edges=edge_sources,
            formal_lineage_run_id=source["formal_lineage_run_id"],
            empirical_package_identity=source[
                "empirical_package_identity"
            ],
            contextual_run_id=source["contextual_run_id"],
            expected_counts=expected_relationship_counts,
        )
        return self._publish(
            output_dir=Path(output_dir),
            inputs=inputs,
            source=source,
            population=population,
            population_identity=population_identity,
            universe=universe,
            edges=edges,
            relationships=relationships,
            expected_relationship_counts=expected_relationship_counts,
        )

    def _verify_sources(
        self,
        inputs: FrozenEquivalenceInputPaths,
    ) -> dict[str, object]:
        parent = _read_json(inputs.parent_provenance)
        _verify_output(document=parent, path=inputs.parent_lattice)
        parent_run_id = _require_sha256(
            parent.get("run_id"),
            "parent_run_id",
        )

        exact_manifest = _read_json(inputs.exact_zero_manifest)
        for path in (
            inputs.exact_zero_summary,
            inputs.exact_zero_details,
            inputs.exact_zero_provenance,
        ):
            _verify_manifest_artifact(
                manifest=exact_manifest,
                path=path,
            )
        exact_provenance = _read_json(inputs.exact_zero_provenance)
        exact_run_id = _require_sha256(
            exact_provenance.get("run_id"),
            "exact_zero_run_id",
        )
        if exact_manifest.get("run_id") != exact_run_id:
            raise ValueError("Exact-Zero run identity mismatch")

        formal_manifest = _read_json(inputs.formal_manifest)
        for path in (inputs.formal_lineage, inputs.formal_provenance):
            _verify_manifest_artifact(
                manifest=formal_manifest,
                path=path,
            )
        formal_provenance = _read_json(inputs.formal_provenance)
        _verify_output(
            document=formal_provenance,
            path=inputs.formal_lineage,
        )
        formal_lineage_run_id = _require_sha256(
            formal_provenance.get("run_id"),
            "formal_lineage_run_id",
        )
        if formal_manifest.get("run_id") != formal_lineage_run_id:
            raise ValueError("Formal lineage run identity mismatch")

        empirical_manifest = _read_json(inputs.empirical_manifest)
        empirical_identity = empirical_manifest.get("identity")
        empirical_package_identity = _require_sha256(
            empirical_manifest.get("package_identity"),
            "empirical_package_identity",
        )
        if (
            not isinstance(empirical_identity, dict)
            or compute_research_run_id(empirical_identity)
            != empirical_package_identity
        ):
            raise ValueError("Empirical package identity mismatch")
        artifacts = empirical_identity.get("artifacts")
        record = (
            artifacts.get(inputs.empirical_inventory.name)
            if isinstance(artifacts, dict)
            else None
        )
        if (
            not isinstance(record, dict)
            or record.get("sha256")
            != hash_file(inputs.empirical_inventory)
        ):
            raise ValueError("Empirical inventory hash mismatch")

        contextual = _read_json(inputs.contextual_provenance)
        _verify_output(
            document=contextual,
            path=inputs.contextual_classification,
        )
        contextual_run_id = _require_sha256(
            contextual.get("run_id"),
            "contextual_run_id",
        )

        formal_rows = _read_csv(inputs.formal_lineage)
        formal_package_ids = {
            _require_sha256(
                row.get("formal_package_identity"),
                "formal_package_identity",
            )
            for row in formal_rows
        }
        if len(formal_package_ids) != 1:
            raise ValueError("Formal package identity is ambiguous")

        return {
            "parent_run_id": parent_run_id,
            "exact_run_id": exact_run_id,
            "exact_provenance": exact_provenance,
            "formal_lineage_run_id": formal_lineage_run_id,
            "formal_package_identity": next(
                iter(formal_package_ids)
            ),
            "empirical_package_identity": empirical_package_identity,
            "contextual_run_id": contextual_run_id,
        }

    def _load_population(
        self,
        path: Path,
        *,
        expected_count: int,
    ) -> tuple[tuple[str, ...], str]:
        rows = _read_csv(path)
        candidates: set[str] = set()
        for row in rows:
            candidates.add(
                _canonical_candidate(row.get("child_candidate"))
            )
            candidates.add(
                _canonical_candidate(row.get("parent_candidate"))
            )
        population = tuple(sorted(candidates))
        if len(population) != expected_count:
            raise ValueError(
                "candidate population accounting mismatch: "
                f"expected {expected_count}, observed {len(population)}"
            )
        identity = compute_research_run_id(
            {
                "contract_version": 1,
                "candidate_population": list(population),
            }
        )
        return population, identity

    def _build_universe(
        self,
        *,
        exact_provenance: Mapping[str, object],
        population_identity: str,
        source_run_ids: tuple[object, ...],
    ) -> CandidateScientificUniverseIdentity:
        identity = exact_provenance.get("identity")
        inputs = identity.get("inputs") if isinstance(identity, dict) else None
        if not isinstance(inputs, dict):
            raise ValueError("Exact-Zero provenance inputs are missing")
        raw_partitions = inputs.get("observation_partitions")
        if not isinstance(raw_partitions, list):
            raise ValueError("observation partition inventory is missing")
        partitions = tuple(
            (
                int(record["year"]),
                _prefixed_sha256(
                    record["sha256"],
                    "observation partition identity",
                ),
            )
            for record in raw_partitions
            if isinstance(record, dict)
        )
        if len(partitions) != len(raw_partitions):
            raise ValueError("invalid observation partition inventory")

        def input_sha(name: str) -> str:
            record = inputs.get(name)
            if not isinstance(record, dict):
                raise ValueError(f"missing scientific input: {name}")
            return _prefixed_sha256(
                record.get("sha256"),
                f"{name} identity",
            )

        ordered_sources = tuple(
            sorted(
                {
                    _require_sha256(value, "source run identity")
                    for value in source_run_ids
                }
            )
        )
        boundary = input_sha("parent_folds")
        feature_contract = input_sha("architecture_manifest")
        candidate_contract = input_sha("candidate_config")
        universe_preimage = {
            "contract_version": 1,
            "candidate_population_identity_sha256": population_identity,
            "observation_partitions": [
                {"year": year, "sha256": digest}
                for year, digest in partitions
            ],
            "boundary_identity_sha256": boundary,
            "feature_contract_identity_sha256": feature_contract,
            "candidate_contract_identity_sha256": candidate_contract,
            "source_run_ids": list(ordered_sources),
        }
        return CandidateScientificUniverseIdentity(
            universe_identity_sha256=compute_research_run_id(
                universe_preimage
            ),
            observation_partitions=partitions,
            boundary_identity_sha256=boundary,
            feature_contract_identity_sha256=feature_contract,
            candidate_contract_identity_sha256=candidate_contract,
            source_run_ids=ordered_sources,
        )

    def _load_edges(
        self,
        *,
        summary_path: Path,
        details_path: Path,
        population: frozenset[str],
        universe: CandidateScientificUniverseIdentity,
        evidence_run_id: str,
        expected_count: int,
    ) -> tuple[
        tuple[CandidateMaskEquivalenceEdge, ...],
        dict[str, tuple[str, str, str, str]],
    ]:
        detail_masks: dict[str, dict[int, str]] = defaultdict(dict)
        for row in _read_csv(details_path):
            edge_identity = _require_sha256(
                row.get("edge_identity_hash"),
                "edge_identity_hash",
            )
            if (
                row.get("masks_identical") != "True"
                or row.get("evidence_status") != "Completed"
            ):
                raise ValueError("incomplete Exact-Zero edge evidence")
            child_mask = _prefixed_sha256(
                row.get("child_mask_sha256"),
                "child mask identity",
            )
            parent_mask = _prefixed_sha256(
                row.get("parent_mask_sha256"),
                "parent mask identity",
            )
            if child_mask != parent_mask:
                raise ValueError("Exact-Zero mask identity mismatch")
            year = int(row["test_year"])
            if year in detail_masks[edge_identity]:
                raise ValueError("duplicate Exact-Zero edge-year")
            detail_masks[edge_identity][year] = child_mask

        edges: list[CandidateMaskEquivalenceEdge] = []
        sources: dict[str, tuple[str, str, str, str]] = {}
        for row in _read_csv(summary_path):
            edge_identity = _require_sha256(
                row.get("edge_identity_hash"),
                "edge_identity_hash",
            )
            if edge_identity in sources:
                raise ValueError("duplicate verified edge")
            if (
                row.get("all_years_identical") != "True"
                or row.get("evidence_status") != "Completed"
            ):
                raise ValueError("unverified Exact-Zero edge")
            child = _canonical_candidate(row.get("child_candidate"))
            parent = _canonical_candidate(row.get("parent_candidate"))
            if child not in population or parent not in population:
                raise ValueError(
                    "verified edge endpoint is outside candidate population"
                )
            candidate_a, candidate_b = _candidate_pair(child, parent)
            annual = detail_masks.get(edge_identity)
            if not annual:
                raise ValueError("verified edge has no annual evidence")
            edge = CandidateMaskEquivalenceEdge(
                edge_identity_sha256=edge_identity,
                candidate_a=candidate_a,
                candidate_b=candidate_b,
                scientific_universe_identity_sha256=(
                    universe.universe_identity_sha256
                ),
                annual_mask_identities=tuple(sorted(annual.items())),
                evidence_run_id=evidence_run_id,
                evidence_complete=True,
            )
            edges.append(edge)
            sources[edge_identity] = (
                candidate_a,
                candidate_b,
                child,
                parent,
            )
        if set(detail_masks) != set(sources):
            raise ValueError("orphan Exact-Zero detail evidence")
        if len(edges) != expected_count:
            raise ValueError(
                "verified edge accounting mismatch: "
                f"expected {expected_count}, observed {len(edges)}"
            )
        return (
            tuple(sorted(edges, key=lambda edge: edge.edge_identity_sha256)),
            sources,
        )

    def _load_relationships(
        self,
        *,
        inputs: FrozenEquivalenceInputPaths,
        edges: Mapping[str, tuple[str, str, str, str]],
        formal_lineage_run_id: str,
        empirical_package_identity: str,
        contextual_run_id: str,
        expected_counts: Mapping[str, int],
    ) -> tuple[CandidateMaskEquivalenceRelationship, ...]:
        relationships: list[CandidateMaskEquivalenceRelationship] = []

        for row in _read_csv(inputs.formal_lineage):
            edge_identity = _require_sha256(
                row.get("edge_identity_hash"),
                "edge_identity_hash",
            )
            edge = edges.get(edge_identity)
            if edge is None:
                raise ValueError("orphan relationship")
            candidate_a, candidate_b, child, parent = edge
            if (
                row.get("child_candidate") != child
                or row.get("parent_candidate") != parent
                or row.get("explanation") != "Formal implication"
            ):
                raise ValueError("Formal relationship mapping mismatch")
            direction = row.get("implication_direction")
            expected_direction = _direction_from_parent(
                candidate_a=candidate_a,
                parent_candidate=parent,
            )
            if direction != expected_direction:
                raise ValueError("Formal implication direction mismatch")
            formal_package_identity = _require_sha256(
                row.get("formal_package_identity"),
                "formal_package_identity",
            )
            evidence = tuple(
                sorted(
                    {
                        formal_package_identity,
                        formal_lineage_run_id,
                    }
                )
            )
            relationships.append(
                self._relationship(
                    edge_identity=edge_identity,
                    candidate_a=candidate_a,
                    candidate_b=candidate_b,
                    explanation="Formal implication",
                    implication_direction=direction,
                    evidence_run_ids=evidence,
                )
            )

        for row in _read_csv(inputs.empirical_inventory):
            edge_identity = _require_sha256(
                row.get("edge_identity_hash"),
                "edge_identity_hash",
            )
            edge = edges.get(edge_identity)
            if edge is None:
                raise ValueError("orphan relationship")
            candidate_a, candidate_b, child, parent = edge
            if (
                row.get("child_candidate") != child
                or row.get("parent_candidate") != parent
            ):
                raise ValueError("Empirical relationship mapping mismatch")
            relationships.append(
                self._relationship(
                    edge_identity=edge_identity,
                    candidate_a=candidate_a,
                    candidate_b=candidate_b,
                    explanation="Empirical implication",
                    implication_direction=_direction_from_parent(
                        candidate_a=candidate_a,
                        parent_candidate=parent,
                    ),
                    evidence_run_ids=(empirical_package_identity,),
                )
            )

        for row in _read_csv(inputs.contextual_classification):
            edge_identity = _require_sha256(
                row.get("edge_identity_hash"),
                "edge_identity_hash",
            )
            edge = edges.get(edge_identity)
            if edge is None:
                raise ValueError("orphan relationship")
            if (
                row.get("mechanism") != "Contextual non-binding"
                or row.get("mechanism_identified") != "True"
            ):
                raise ValueError("incomplete Contextual relationship")
            candidate_a, candidate_b, _, _ = edge
            relationships.append(
                self._relationship(
                    edge_identity=edge_identity,
                    candidate_a=candidate_a,
                    candidate_b=candidate_b,
                    explanation="Contextual non-binding",
                    implication_direction="not_applicable",
                    evidence_run_ids=(contextual_run_id,),
                )
            )

        seen_identities: set[str] = set()
        counts: Counter[str] = Counter()
        for relationship in relationships:
            if (
                relationship.relationship_identity_sha256
                in seen_identities
            ):
                raise ValueError("duplicate relationship identity")
            seen_identities.add(
                relationship.relationship_identity_sha256
            )
            counts[relationship.explanation] += 1
        if dict(counts) != dict(expected_counts):
            raise ValueError(
                "relationship accounting mismatch: "
                f"expected {dict(expected_counts)}, "
                f"observed {dict(counts)}"
            )
        return tuple(
            sorted(
                relationships,
                key=lambda item: item.relationship_identity_sha256,
            )
        )

    @staticmethod
    def _relationship(
        *,
        edge_identity: str,
        candidate_a: str,
        candidate_b: str,
        explanation: str,
        implication_direction: str,
        evidence_run_ids: tuple[str, ...],
    ) -> CandidateMaskEquivalenceRelationship:
        identity = compute_research_run_id(
            {
                "contract_version": 1,
                "edge_identity_sha256": edge_identity,
                "candidate_a": candidate_a,
                "candidate_b": candidate_b,
                "explanation": explanation,
                "implication_direction": implication_direction,
                "evidence_run_ids": list(evidence_run_ids),
            }
        )
        return CandidateMaskEquivalenceRelationship(
            relationship_identity_sha256=identity,
            edge_identity_sha256=edge_identity,
            candidate_a=candidate_a,
            candidate_b=candidate_b,
            explanation=explanation,  # type: ignore[arg-type]
            implication_direction=implication_direction,  # type: ignore[arg-type]
            evidence_run_ids=evidence_run_ids,
        )

    def _publish(
        self,
        *,
        output_dir: Path,
        inputs: FrozenEquivalenceInputPaths,
        source: Mapping[str, object],
        population: tuple[str, ...],
        population_identity: str,
        universe: CandidateScientificUniverseIdentity,
        edges: tuple[CandidateMaskEquivalenceEdge, ...],
        relationships: tuple[
            CandidateMaskEquivalenceRelationship,
            ...,
        ],
        expected_relationship_counts: Mapping[str, int],
    ) -> dict[str, object]:
        source_hashes = {
            name: hash_file(path)
            for name, path in sorted(vars(inputs).items())
        }
        identity = {
            "schema_version": 1,
            "workflow": {
                "name": "candidate_mask_equivalence_input_package",
                "version": 1,
            },
            "scientific_universe_identity_sha256": (
                universe.universe_identity_sha256
            ),
            "candidate_population_identity_sha256": (
                population_identity
            ),
            "source_artifacts": {
                name: {"sha256": digest}
                for name, digest in source_hashes.items()
            },
            "source_run_ids": {
                name: value
                for name, value in sorted(source.items())
                if name.endswith("_run_id")
                or name.endswith("_package_identity")
            },
            "parameters": {
                "package_contract_version": PACKAGE_CONTRACT_VERSION,
                "expected_population_count": len(population),
                "expected_edge_count": len(edges),
                "expected_relationship_counts": dict(
                    sorted(expected_relationship_counts.items())
                ),
            },
        }
        package_run_id = compute_research_run_id(identity)
        publisher = ImmutableResearchPublisher(output_dir)
        with publisher as staging:
            population_path = staging / POPULATION_NAME
            _write_csv(
                path=population_path,
                fieldnames=("candidate",),
                rows=[
                    {"candidate": candidate}
                    for candidate in population
                ],
            )
            edges_path = staging / EDGES_NAME
            _write_csv(
                path=edges_path,
                fieldnames=(
                    "edge_identity_sha256",
                    "candidate_a",
                    "candidate_b",
                    "scientific_universe_identity_sha256",
                    "annual_mask_identities",
                    "evidence_run_id",
                    "evidence_complete",
                    "contract_version",
                ),
                rows=[
                    {
                        **asdict(edge),
                        "annual_mask_identities": json.dumps(
                            edge.annual_mask_identities,
                            separators=(",", ":"),
                        ),
                    }
                    for edge in edges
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
                    for relationship in relationships
                ],
            )
            universe_path = staging / UNIVERSE_NAME
            _write_json(
                universe_path,
                {
                    **asdict(universe),
                    "candidate_population_identity_sha256": (
                        population_identity
                    ),
                },
            )
            relationship_counts = Counter(
                relationship.explanation
                for relationship in relationships
            )
            summary_path = staging / SUMMARY_NAME
            _write_json(
                summary_path,
                {
                    "schema_version": 1,
                    "package_run_id": package_run_id,
                    "population_count": len(population),
                    "edge_count": len(edges),
                    "relationship_count": len(relationships),
                    "relationship_counts": dict(
                        sorted(relationship_counts.items())
                    ),
                    "orphan_edge_count": 0,
                    "orphan_relationship_count": 0,
                    "reconciled": True,
                },
            )
            scientific_paths = {
                POPULATION_NAME: population_path,
                EDGES_NAME: edges_path,
                RELATIONSHIPS_NAME: relationships_path,
                UNIVERSE_NAME: universe_path,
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
                    "run_id": package_run_id,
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
                    "run_id": package_run_id,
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
                POPULATION_NAME,
                EDGES_NAME,
                RELATIONSHIPS_NAME,
                UNIVERSE_NAME,
                SUMMARY_NAME,
                PROVENANCE_NAME,
                MANIFEST_NAME,
            )
            verified = publisher.verify(artifact_names)
            package = publisher.promote()
        return {
            "output_dir": str(package.output_dir),
            "package_run_id": package_run_id,
            "universe_identity_sha256": (
                universe.universe_identity_sha256
            ),
            "population_count": len(population),
            "edge_count": len(edges),
            "relationship_count": len(relationships),
            "artifacts": tuple(record.name for record in verified),
        }
