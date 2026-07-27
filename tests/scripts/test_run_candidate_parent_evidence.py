from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest

from scripts.run_candidate_parent_evidence import run
from src.research.provenance.canonical import (
    compute_research_run_id,
)


def _write_inputs(tmp_path: Path) -> dict[str, Path]:
    child_source = tmp_path / "focused_validated.csv"
    pd.DataFrame(
        {
            "candidate": [
                (
                    "weekday=Monday"
                    "__session=London"
                    "__atr_regime=high"
                    "__pdh_distance_bucket=near"
                    "__breakout_strength_bucket=Q1"
                ),
                (
                    "weekday=Tuesday"
                    "__session=London"
                    "__atr_regime=high"
                    "__pdh_distance_bucket=near"
                    "__breakout_strength_bucket=Q1"
                ),
            ]
        }
    ).to_csv(child_source, index=False)

    child_identity = {
        "schema_version": 1,
        "workflow": {
            "name": "candidate_statistical_validation",
            "version": 1,
        },
        "inputs": {
            "observation_partitions": [
                {
                    "year": year,
                    "sha256": f"{year:064x}",
                }
                for year in range(2015, 2027)
            ]
        },
    }
    child_provenance = tmp_path / "focused.provenance.json"
    child_provenance.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "run_id": compute_research_run_id(
                    child_identity
                ),
                "identity": child_identity,
            }
        ),
        encoding="utf-8",
    )

    config = tmp_path / "candidate_discovery.yaml"
    config.write_text(
        """
candidate_discovery:
  include_single_dimension: false
  max_depth: 3
  dimensions:
    session:
      - London
  signal_filters:
    - name: atr_regime
      params:
        dimension: atr_regime
        value: high
""".lstrip(),
        encoding="utf-8",
    )
    return {
        "child_source": child_source,
        "child_provenance": child_provenance,
        "config": config,
    }


def test_run_publishes_deterministic_parent_evidence_package(
    tmp_path: Path,
) -> None:
    paths = _write_inputs(tmp_path)
    evaluated: list[list[str]] = []

    def discovery_runner(**kwargs) -> None:
        candidates = (
            kwargs["candidate_source"].get_candidates()
        )
        evaluated.append(
            [candidate.name for candidate in candidates]
        )
        pd.DataFrame(
            [
                {
                    "candidate": candidate.name,
                    "test_year": 2016,
                    "count": 1,
                    "mean_r": 0.01,
                }
                for candidate in candidates
            ]
        ).to_csv(kwargs["output_path"], index=False)

    output_dir = tmp_path / "parent-run-a"
    result = run(
        child_source_path=paths["child_source"],
        child_provenance_path=paths[
            "child_provenance"
        ],
        candidate_config_path=paths["config"],
        output_dir=output_dir,
        discovery_runner=discovery_runner,
        git_commit="fixed-commit",
    )

    assert result["child_count"] == 2
    assert result["edge_count"] == 8
    assert result["unique_parent_count"] == 7
    assert len(evaluated) == 1
    assert evaluated[0] == sorted(set(evaluated[0]))
    assert len(evaluated[0]) == 7

    lattice = pd.read_csv(
        output_dir / "parent_evidence_lattice.csv"
    )
    parents = pd.read_csv(
        output_dir / "parent_evidence_candidates.csv"
    )
    folds = pd.read_csv(
        output_dir
        / "parent_evidence_walk_forward.csv"
    )
    provenance = json.loads(
        (
            output_dir
            / "parent_evidence.provenance.json"
        ).read_text(encoding="utf-8")
    )

    assert list(lattice.columns) == [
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
    assert list(parents.columns) == [
        "parent_candidate",
        "parent_depth",
        "source_edge_count",
        "parent_ordinal",
        "lattice_run_id",
        "contract_version",
    ]
    assert {
        "parent_candidate",
        "test_year",
        "mean_r",
        "parent_source_run_id",
    }.issubset(folds.columns)
    assert not lattice.duplicated(
        [
            "child_candidate",
            "removed_property_name",
            "parent_candidate",
        ]
    ).any()
    assert not parents["parent_candidate"].duplicated().any()
    assert set(lattice["parent_candidate"]) == set(
        parents["parent_candidate"]
    )
    assert provenance["run_id"] == (
        compute_research_run_id(
            provenance["identity"]
        )
    )
    assert provenance["identity"]["code"] == {
        "git_commit": "fixed-commit"
    }
    assert "output_dir" not in json.dumps(
        provenance["identity"]
    )
    assert (
        output_dir / "artifact_sha256.json"
    ).exists()

    second_dir = tmp_path / "parent-run-b"
    run(
        child_source_path=paths["child_source"],
        child_provenance_path=paths[
            "child_provenance"
        ],
        candidate_config_path=paths["config"],
        output_dir=second_dir,
        discovery_runner=discovery_runner,
        git_commit="fixed-commit",
    )
    for name in (
        "parent_evidence_lattice.csv",
        "parent_evidence_candidates.csv",
        "parent_evidence_walk_forward.csv",
        "parent_evidence.provenance.json",
        "artifact_sha256.json",
    ):
        assert (output_dir / name).read_bytes() == (
            second_dir / name
        ).read_bytes()

    with pytest.raises(FileExistsError):
        run(
            child_source_path=paths["child_source"],
            child_provenance_path=paths[
                "child_provenance"
            ],
            candidate_config_path=paths["config"],
            output_dir=output_dir,
            discovery_runner=discovery_runner,
            git_commit="fixed-commit",
        )


def test_run_fails_closed_without_publishing_partial_package(
    tmp_path: Path,
) -> None:
    paths = _write_inputs(tmp_path)
    output_dir = tmp_path / "failed-parent-run"

    def interrupted_discovery_runner(**kwargs) -> None:
        Path(kwargs["output_path"]).write_text(
            "candidate,test_year,mean_r\n",
            encoding="utf-8",
        )
        raise RuntimeError("interrupted")

    with pytest.raises(RuntimeError, match="interrupted"):
        run(
            child_source_path=paths["child_source"],
            child_provenance_path=paths[
                "child_provenance"
            ],
            candidate_config_path=paths["config"],
            output_dir=output_dir,
            discovery_runner=(
                interrupted_discovery_runner
            ),
            git_commit="fixed-commit",
        )

    assert not output_dir.exists()
    assert not list(
        tmp_path.glob(f".{output_dir.name}.*")
    )


def test_run_rejects_mismatched_child_provenance_before_evaluation(
    tmp_path: Path,
) -> None:
    paths = _write_inputs(tmp_path)
    provenance = json.loads(
        paths["child_provenance"].read_text(
            encoding="utf-8"
        )
    )
    provenance["run_id"] = "sha256:" + "0" * 64
    paths["child_provenance"].write_text(
        json.dumps(provenance),
        encoding="utf-8",
    )
    calls: list[bool] = []

    with pytest.raises(
        ValueError,
        match="child provenance run_id mismatch",
    ):
        run(
            child_source_path=paths["child_source"],
            child_provenance_path=paths[
                "child_provenance"
            ],
            candidate_config_path=paths["config"],
            output_dir=tmp_path / "invalid-run",
            discovery_runner=lambda **kwargs: calls.append(
                True
            ),
            git_commit="fixed-commit",
        )

    assert calls == []
    assert not (tmp_path / "invalid-run").exists()


def test_run_records_unsupported_parent_folds_without_imputation(
    tmp_path: Path,
) -> None:
    paths = _write_inputs(tmp_path)

    def discovery_runner(**kwargs) -> None:
        candidates = (
            kwargs["candidate_source"].get_candidates()
        )
        rows = [
            {
                "candidate": candidate.name,
                "test_year": 2016,
                "count": 1,
                "mean_r": 0.25,
            }
            for candidate in candidates
        ]
        rows.extend(
            [
                {
                    "candidate": candidates[0].name,
                    "test_year": 2017,
                    "count": 0,
                    "mean_r": None,
                },
                {
                    "candidate": candidates[1].name,
                    "test_year": 2018,
                    "count": 2,
                    "mean_r": float("inf"),
                },
            ]
        )
        pd.DataFrame(rows).to_csv(
            kwargs["output_path"],
            index=False,
        )

    output_dir = tmp_path / "unsupported-folds"
    run(
        child_source_path=paths["child_source"],
        child_provenance_path=paths[
            "child_provenance"
        ],
        candidate_config_path=paths["config"],
        output_dir=output_dir,
        discovery_runner=discovery_runner,
        git_commit="fixed-commit",
    )

    folds = pd.read_csv(
        output_dir
        / "parent_evidence_walk_forward.csv"
    )
    exclusions = pd.read_csv(
        output_dir
        / "parent_evidence_fold_exclusions.csv"
    )

    assert len(folds) == 7
    assert folds["mean_r"].notna().all()
    assert exclusions[
        [
            "parent_candidate",
            "test_year",
            "reason",
        ]
    ].to_dict("records") == [
        {
            "parent_candidate": (
                sorted(
                    {
                        candidate
                        for candidate in folds[
                            "parent_candidate"
                        ]
                    }
                )[0]
            ),
            "test_year": 2017,
            "reason": "zero_trade",
        },
        {
            "parent_candidate": (
                sorted(
                    {
                        candidate
                        for candidate in folds[
                            "parent_candidate"
                        ]
                    }
                )[1]
            ),
            "test_year": 2018,
            "reason": "nonfinite_mean_r",
        },
    ]
