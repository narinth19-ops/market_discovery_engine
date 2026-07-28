from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import pytest

from src.research.provenance.canonical import compute_research_run_id
from src.research.reporting.formal_implication_lineage import (
    publish_formal_implication_lineage,
)


def _sha(character: str) -> str:
    return f"sha256:{character * 64}"


def _write_json(path: Path, value: object) -> None:
    path.write_text(
        json.dumps(value, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _write_sources(tmp_path: Path) -> tuple[Path, Path, Path]:
    formal_dir = tmp_path / "formal"
    formal_dir.mkdir(parents=True)
    proof = formal_dir / "proofs.txt"
    proof.write_text("approved formal proofs\n", encoding="utf-8")
    formal_identity = {
        "schema_version": 1,
        "classification_counts": {
            "formal_implication": 2,
            "not_formally_implied": 2,
        },
        "artifacts": {
            proof.name: {
                "sha256": hashlib.sha256(
                    proof.read_bytes()
                ).hexdigest(),
            }
        },
    }
    formal_manifest = {
        "schema_version": 1,
        "identity": formal_identity,
        "package_identity": compute_research_run_id(
            formal_identity
        ),
    }
    formal_path = formal_dir / "research_manifest.json"
    _write_json(formal_path, formal_manifest)

    exact_dir = tmp_path / "exact"
    exact_dir.mkdir()
    rows = [
        {
            "edge_identity_hash": _sha("4"),
            "child_candidate": (
                "atr_regime=high__pdh_distance_bucket=below"
                "__pdl_distance_bucket=near"
            ),
            "parent_candidate": (
                "atr_regime=high__pdl_distance_bucket=near"
            ),
            "removed_property": "pdh_distance_bucket",
            "removed_property_value": "below",
        },
        {
            "edge_identity_hash": _sha("2"),
            "child_candidate": (
                "atr_regime=high__pdh_distance_bucket=below"
                "__pdl_distance_bucket=below"
            ),
            "parent_candidate": (
                "atr_regime=high__pdl_distance_bucket=below"
            ),
            "removed_property": "pdh_distance_bucket",
            "removed_property_value": "below",
        },
        {
            "edge_identity_hash": _sha("3"),
            "child_candidate": (
                "atr_regime=high__pdh_distance_bucket=near"
                "__pdl_distance_bucket=above"
            ),
            "parent_candidate": (
                "atr_regime=high__pdh_distance_bucket=near"
            ),
            "removed_property": "pdl_distance_bucket",
            "removed_property_value": "above",
        },
        {
            "edge_identity_hash": _sha("1"),
            "child_candidate": (
                "atr_regime=high__pdh_distance_bucket=above"
                "__pdl_distance_bucket=above"
            ),
            "parent_candidate": (
                "atr_regime=high__pdh_distance_bucket=above"
            ),
            "removed_property": "pdl_distance_bucket",
            "removed_property_value": "above",
        },
    ]
    summary_path = exact_dir / "exact_zero_mask_identity_summary.csv"
    with summary_path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=tuple(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary_sha = hashlib.sha256(summary_path.read_bytes()).hexdigest()
    exact_run_id = _sha("9")
    exact_manifest = {
        "schema_version": 1,
        "run_id": exact_run_id,
        "artifacts": {
            summary_path.name: {"sha256": summary_sha},
        },
    }
    exact_manifest_path = exact_dir / "manifest.json"
    _write_json(exact_manifest_path, exact_manifest)
    return formal_path, summary_path, exact_manifest_path


def _publish(tmp_path: Path, name: str = "published") -> dict[str, object]:
    formal, summary, exact_manifest = _write_sources(
        tmp_path / name
    )
    return publish_formal_implication_lineage(
        formal_manifest_path=formal,
        exact_zero_summary_path=summary,
        exact_zero_manifest_path=exact_manifest,
        output_dir=tmp_path / f"{name}-output",
    )


def test_publishes_complete_formal_implication_lineage(
    tmp_path: Path,
) -> None:
    result = _publish(tmp_path)
    output_dir = Path(result["output_dir"])

    with (output_dir / "formal_implication_lineage.csv").open(
        newline="",
        encoding="utf-8",
    ) as source:
        rows = list(csv.DictReader(source))
    summary = json.loads(
        (output_dir / "formal_implication_summary.json").read_text()
    )

    assert len(rows) == 2
    assert [row["edge_identity_hash"] for row in rows] == [
        _sha("1"),
        _sha("2"),
    ]
    assert [row["proof_template"] for row in rows] == ["T2", "T1"]
    assert {row["explanation"] for row in rows} == {
        "Formal implication"
    }
    assert len({row["lineage_identity_sha256"] for row in rows}) == 2
    first = rows[0]
    assert first["lineage_identity_sha256"] == compute_research_run_id(
        {
            "edge_identity_hash": first["edge_identity_hash"],
            "explanation": first["explanation"],
            "implication_direction": first["implication_direction"],
            "proof_template": first["proof_template"],
            "formal_package_identity": first[
                "formal_package_identity"
            ],
            "lineage_contract_version": 1,
        }
    )
    assert summary["expected_formal_implication_count"] == 2
    assert summary["published_lineage_count"] == 2
    assert summary["unique_edge_count"] == 2
    assert summary["reconciled"] is True
    assert sorted(path.name for path in output_dir.iterdir()) == [
        "formal_implication_lineage.csv",
        "formal_implication_summary.json",
        "manifest.json",
        "provenance.json",
    ]


def test_publication_is_byte_deterministic(tmp_path: Path) -> None:
    first = _publish(tmp_path, "first")
    second = _publish(tmp_path, "second")

    first_dir = Path(first["output_dir"])
    second_dir = Path(second["output_dir"])
    for name in (
        "formal_implication_lineage.csv",
        "formal_implication_summary.json",
        "manifest.json",
        "provenance.json",
    ):
        assert (first_dir / name).read_bytes() == (
            second_dir / name
        ).read_bytes()


def test_rejects_orphan_formal_mapping(
    tmp_path: Path,
) -> None:
    formal, summary, exact_manifest = _write_sources(tmp_path / "source")
    rows = list(csv.DictReader(summary.open(newline="", encoding="utf-8")))
    rows[1]["parent_candidate"] = (
        "atr_regime=high__session=London"
    )
    with summary.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=tuple(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    manifest = json.loads(exact_manifest.read_text())
    manifest["artifacts"][summary.name]["sha256"] = hashlib.sha256(
        summary.read_bytes()
    ).hexdigest()
    _write_json(exact_manifest, manifest)

    with pytest.raises(ValueError, match="orphan Exact-Zero edge mapping"):
        publish_formal_implication_lineage(
            formal_manifest_path=formal,
            exact_zero_summary_path=summary,
            exact_zero_manifest_path=exact_manifest,
            output_dir=tmp_path / "output",
        )


def test_rejects_duplicate_exact_zero_edge_identity(
    tmp_path: Path,
) -> None:
    formal, summary, exact_manifest = _write_sources(tmp_path / "source")
    rows = list(csv.DictReader(summary.open(newline="", encoding="utf-8")))
    rows[1]["edge_identity_hash"] = rows[0]["edge_identity_hash"]
    with summary.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=tuple(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    manifest = json.loads(exact_manifest.read_text())
    manifest["artifacts"][summary.name]["sha256"] = hashlib.sha256(
        summary.read_bytes()
    ).hexdigest()
    _write_json(exact_manifest, manifest)

    with pytest.raises(ValueError, match="duplicate Exact-Zero edge"):
        publish_formal_implication_lineage(
            formal_manifest_path=formal,
            exact_zero_summary_path=summary,
            exact_zero_manifest_path=exact_manifest,
            output_dir=tmp_path / "output",
        )


def test_rejects_malformed_formal_package_identity(
    tmp_path: Path,
) -> None:
    formal, summary, exact_manifest = _write_sources(tmp_path / "source")
    manifest = json.loads(formal.read_text())
    manifest["package_identity"] = "bad"
    _write_json(formal, manifest)

    with pytest.raises(ValueError, match="formal_package_identity"):
        publish_formal_implication_lineage(
            formal_manifest_path=formal,
            exact_zero_summary_path=summary,
            exact_zero_manifest_path=exact_manifest,
            output_dir=tmp_path / "output",
        )


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("edge_identity_hash", "bad", "edge_identity_hash"),
        ("child_candidate", "not-canonical", "canonical candidate"),
    ],
)
def test_rejects_malformed_source_identity(
    tmp_path: Path,
    field: str,
    value: str,
    message: str,
) -> None:
    formal, summary, exact_manifest = _write_sources(tmp_path / field)
    rows = list(csv.DictReader(summary.open(newline="", encoding="utf-8")))
    rows[0][field] = value
    with summary.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=tuple(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    manifest = json.loads(exact_manifest.read_text())
    manifest["artifacts"][summary.name]["sha256"] = hashlib.sha256(
        summary.read_bytes()
    ).hexdigest()
    _write_json(exact_manifest, manifest)

    with pytest.raises(ValueError, match=message):
        publish_formal_implication_lineage(
            formal_manifest_path=formal,
            exact_zero_summary_path=summary,
            exact_zero_manifest_path=exact_manifest,
            output_dir=tmp_path / "output",
        )
