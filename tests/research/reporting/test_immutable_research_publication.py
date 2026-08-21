from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from src.research.reporting.immutable_research_publication import (
    ImmutableResearchPublisher,
    hash_file,
)


def _legacy_package(path: Path, run_id: str) -> None:
    path.mkdir()
    summary = path / "summary.csv"
    summary.write_bytes(b"candidate,count\nexample,1\n")
    summary_hash = hashlib.sha256(summary.read_bytes()).hexdigest()
    provenance = {
        "schema_version": 1,
        "run_id": run_id,
        "identity": {"workflow": "example"},
        "outputs": {
            "summary.csv": {"sha256": summary_hash},
        },
    }
    provenance_path = path / "provenance.json"
    provenance_path.write_text(
        json.dumps(provenance, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    manifest = {
        "schema_version": 1,
        "run_id": run_id,
        "artifacts": {
            "provenance.json": {
                "sha256": hashlib.sha256(
                    provenance_path.read_bytes()
                ).hexdigest(),
            },
            "summary.csv": {"sha256": summary_hash},
        },
    }
    (path / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def test_publisher_reproduces_legacy_package_bytes(
    tmp_path: Path,
) -> None:
    run_id = "sha256:" + "a" * 64
    legacy = tmp_path / "legacy"
    published = tmp_path / "published"
    _legacy_package(legacy, run_id)

    publisher = ImmutableResearchPublisher(published)
    with publisher as staging:
        for name in ("summary.csv", "provenance.json", "manifest.json"):
            (staging / name).write_bytes((legacy / name).read_bytes())
        verified = publisher.verify(
            ("summary.csv", "provenance.json", "manifest.json")
        )
        result = publisher.promote()

    assert tuple(record.name for record in verified) == (
        "summary.csv",
        "provenance.json",
        "manifest.json",
    )
    assert result.output_dir == published
    assert result.artifacts == verified
    assert sorted(path.name for path in published.iterdir()) == [
        "manifest.json",
        "provenance.json",
        "summary.csv",
    ]
    for name in ("summary.csv", "provenance.json", "manifest.json"):
        assert (published / name).read_bytes() == (
            legacy / name
        ).read_bytes()
    assert hash_file(published / "summary.csv") == hash_file(
        legacy / "summary.csv"
    )


def test_publisher_rejects_existing_output(
    tmp_path: Path,
) -> None:
    output = tmp_path / "existing"
    output.mkdir()

    with pytest.raises(
        FileExistsError,
        match="immutable output already exists",
    ):
        ImmutableResearchPublisher(output)


def test_publisher_cleans_staging_after_failure(
    tmp_path: Path,
) -> None:
    output = tmp_path / "failed"
    publisher = ImmutableResearchPublisher(output)

    with pytest.raises(RuntimeError, match="stop"):
        with publisher as staging:
            (staging / "partial.csv").write_text(
                "partial\n",
                encoding="utf-8",
            )
            raise RuntimeError("stop")

    assert not output.exists()
    assert not list(tmp_path.glob(".failed.*"))


def test_publisher_rejects_escaping_artifact_name(
    tmp_path: Path,
) -> None:
    output = tmp_path / "invalid"
    publisher = ImmutableResearchPublisher(output)

    with publisher as staging:
        (staging / "valid.csv").write_text(
            "value\n",
            encoding="utf-8",
        )
        with pytest.raises(
            ValueError,
            match="relative file name",
        ):
            publisher.verify(("../valid.csv",))


def test_publisher_rejects_unverified_manifest_mutation_before_promotion(
    tmp_path: Path,
) -> None:
    output = tmp_path / "published"
    publisher = ImmutableResearchPublisher(output)

    with publisher as staging:
        (staging / "result.json").write_bytes(b"{}")
        manifest = staging / "manifest.json"
        manifest.write_bytes(b'{"version":1}')

        publisher.verify(("result.json",))
        manifest.write_bytes(b'{"version":2}')

        with pytest.raises(
            ValueError,
            match="not verified",
        ):
            publisher.promote()

    assert not output.exists()
