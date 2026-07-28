from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd
import pytest

from scripts.run_contextual_non_binding_study import (
    ARTIFACT_NAMES,
    run,
)
from src.research.analysis.contextual_relaxation_domain import (
    EdgeMechanismClassification,
    StudyReconciliation,
)


EDGE_HASH = "sha256:" + "a" * 64


class _Repository:
    def __init__(self, cache_dir: Path) -> None:
        self.cache_dir = cache_dir

    def cache_files(self) -> list[Path]:
        return sorted(self.cache_dir.glob("observations_*.parquet"))

    @staticmethod
    def extract_year(path: Path) -> int:
        return int(path.stem.split("_")[-1])

    def iter_years(self):
        for path in self.cache_files():
            yield self.extract_year(path), pd.DataFrame(
                {"timestamp": [pd.Timestamp("2020-01-01")]}
            )


class _Accountant:
    def __init__(self) -> None:
        self.calls = []

    def account(self, **kwargs):
        self.calls.append(
            (
                kwargs["edge"].edge_identity_hash,
                kwargs["partition_identity"].test_year,
            )
        )
        return ()


class _Classifier:
    def __init__(self, configuration) -> None:
        self.configuration = configuration

    def classify(self, *, edge, records):
        assert records == ()
        return EdgeMechanismClassification(
            edge_identity_hash=edge.edge_identity_hash,
            mechanism="Data-support absence",
            expected_record_count=22,
            observed_record_count=22,
            mechanism_identified=True,
            reason=None,
        )


class _Reconciler:
    reconciled = True

    def __init__(self, configuration) -> None:
        self.configuration = configuration

    def reconcile(self, *, edges, records, classifications):
        assert len(edges) == 1
        assert records == ()
        assert len(classifications) == 1
        return StudyReconciliation(
            expected_edge_count=1,
            observed_edge_count=1,
            expected_record_count=22,
            observed_record_count=22,
            classified_edge_count=1,
            unresolved_edge_count=0,
            duplicate_record_count=0,
            missing_record_count=0,
            silent_loss_count=0,
            reconciled=self.reconciled,
        )


def _inputs(tmp_path: Path) -> dict[str, object]:
    tmp_path.mkdir(parents=True, exist_ok=True)
    census = tmp_path / "edges.csv"
    pd.DataFrame(
        [
            {
                "edge_identity_hash": EDGE_HASH,
                "child_candidate": (
                    "pdh_distance_bucket=below"
                    "__session=London__weekday=Monday"
                ),
                "parent_candidate": (
                    "session=London__weekday=Monday"
                ),
                "removed_property": "pdh_distance_bucket",
                "removed_property_value": "below",
                "context_dimensions": "weekday + session",
            }
        ]
    ).to_csv(census, index=False)
    prereg_dir = tmp_path / "prereg"
    prereg_dir.mkdir()
    document = prereg_dir / "protocol.md"
    document.write_text("frozen\n", encoding="utf-8")
    package_identity = "sha256:" + "9" * 64
    manifest = prereg_dir / "research_manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "identity": {
                    "artifacts": {
                        document.name: {
                            "sha256": hashlib.sha256(
                                document.read_bytes()
                            ).hexdigest()
                        }
                    },
                    "population": {
                        "edges": 1,
                        "years": list(range(2016, 2027)),
                    },
                },
                "package_identity": package_identity,
            }
        ),
        encoding="utf-8",
    )
    boundaries = tmp_path / "boundaries.csv"
    pd.DataFrame(
        [
            {
                "parent_candidate": (
                    "session=London__weekday=Monday"
                ),
                "test_year": year,
                "q1_atr": 1.0,
                "q2_atr": 2.0,
                "q1_range_compression": 1.0,
                "q2_range_compression": 2.0,
                "q1_parkinson_volatility": 1.0,
                "q2_parkinson_volatility": 2.0,
            }
            for year in range(2016, 2027)
        ]
    ).to_csv(boundaries, index=False)
    cache = tmp_path / "cache"
    cache.mkdir()
    for year in range(2016, 2027):
        (cache / f"observations_{year}.parquet").write_bytes(
            f"partition-{year}".encode()
        )
    return {
        "edge_census_path": census,
        "preregistration_manifest_path": manifest,
        "parent_boundaries_path": boundaries,
        "cache_dir": cache,
        "expected_preregistration_sha256": hashlib.sha256(
            manifest.read_bytes()
        ).hexdigest(),
        "expected_package_identity": package_identity,
        "expected_edge_census_sha256": hashlib.sha256(
            census.read_bytes()
        ).hexdigest(),
        "expected_parent_boundaries_sha256": hashlib.sha256(
            boundaries.read_bytes()
        ).hexdigest(),
        "repository": _Repository(cache),
    }


def _run(tmp_path: Path, output_name: str, accountant=None):
    inputs = _inputs(tmp_path)
    return run(
        **inputs,
        output_dir=tmp_path / output_name,
        git_commit="fixed-commit",
        accountant=accountant or _Accountant(),
        classifier_factory=_Classifier,
        reconciler_factory=_Reconciler,
    )


def test_run_orchestrates_and_publishes_deterministically(
    tmp_path: Path,
) -> None:
    accountant = _Accountant()
    first = _run(tmp_path / "first", "output", accountant)
    second = _run(tmp_path / "second", "output")
    first_dir = first["output_dir"]
    second_dir = second["output_dir"]

    assert len(accountant.calls) == 11
    assert first["reconciled"]
    assert sorted(path.name for path in first_dir.iterdir()) == sorted(
        ARTIFACT_NAMES
    )
    assert first["run_id"] == second["run_id"]
    for name in ARTIFACT_NAMES:
        assert (first_dir / name).read_bytes() == (
            second_dir / name
        ).read_bytes()
    manifest = json.loads(
        (first_dir / "manifest.json").read_text(
            encoding="utf-8"
        )
    )
    for name, record in manifest["artifacts"].items():
        assert hashlib.sha256(
            (first_dir / name).read_bytes()
        ).hexdigest() == record["sha256"]


def test_reconciliation_failure_aborts_without_partial_publication(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(_Reconciler, "reconciled", False)
    inputs = _inputs(tmp_path)
    output = tmp_path / "output"

    with pytest.raises(
        ValueError,
        match="reconciliation failed",
    ):
        run(
            **inputs,
            output_dir=output,
            git_commit="fixed-commit",
            accountant=_Accountant(),
            classifier_factory=_Classifier,
            reconciler_factory=_Reconciler,
        )

    assert not output.exists()
    assert not list(tmp_path.glob(".output.*"))


def test_preregistration_mismatch_aborts_before_accounting(
    tmp_path: Path,
) -> None:
    inputs = _inputs(tmp_path)
    inputs["expected_preregistration_sha256"] = "0" * 64
    accountant = _Accountant()

    with pytest.raises(
        ValueError,
        match="manifest hash",
    ):
        run(
            **inputs,
            output_dir=tmp_path / "output",
            accountant=accountant,
            classifier_factory=_Classifier,
            reconciler_factory=_Reconciler,
        )

    assert accountant.calls == []
    assert not (tmp_path / "output").exists()


def test_accounting_failure_leaves_no_partial_publication(
    tmp_path: Path,
) -> None:
    class FailingAccountant:
        def account(self, **kwargs):
            raise RuntimeError("accounting failed")

    with pytest.raises(RuntimeError, match="accounting failed"):
        _run(tmp_path, "output", FailingAccountant())

    assert not (tmp_path / "output").exists()


def test_existing_output_prevents_duplicate_execution(
    tmp_path: Path,
) -> None:
    _run(tmp_path, "output")
    accountant = _Accountant()

    with pytest.raises(FileExistsError):
        _run(tmp_path, "output", accountant)

    assert accountant.calls == []
