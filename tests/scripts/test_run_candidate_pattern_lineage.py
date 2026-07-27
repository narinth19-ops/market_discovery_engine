from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pandas as pd

from src.research.provenance.canonical import (
    compute_research_run_id,
)


SCRIPT = Path(
    "scripts/run_candidate_pattern_lineage.py"
)


def _write_inputs(tmp_path: Path) -> dict[str, Path]:
    selection_path = tmp_path / "selection.csv"
    canonical_path = tmp_path / "canonical.csv"
    clusters_path = tmp_path / "clusters.csv"
    config_path = tmp_path / "candidate_discovery.yaml"
    validation_provenance_path = (
        tmp_path / "validated.provenance.json"
    )

    pd.DataFrame(
        {
            "candidate": [
                (
                    "atr_regime=high"
                    "__session=London"
                    "__weekday=Monday"
                ),
                (
                    "atr_regime=high"
                    "__weekday=Tuesday"
                ),
            ],
            "selected": [True, False],
        }
    ).to_csv(selection_path, index=False)

    pd.DataFrame(
        {
            "canonical_rank": [1],
            "pattern": ["session=London"],
            "selection_reason": ["root_pattern"],
        }
    ).to_csv(canonical_path, index=False)

    pd.DataFrame(
        {
            "cluster_id": ["CLUSTER_0001"],
            "canonical_rank": [1],
            "pattern": ["session=London"],
            "cluster_representative": [
                "session=London"
            ],
            "similarity_to_representative": [1.0],
        }
    ).to_csv(clusters_path, index=False)

    config_path.write_text(
        """
candidate_discovery:
  include_single_dimension: false
  max_depth: 3
  dimensions:
    atr_regime:
      - high
    session:
      - London
  signal_filters:
    - name: atr_regime
      params:
        dimension: atr_regime
        value: high
""".strip()
        + "\n",
        encoding="utf-8",
    )

    validation_identity = {
        "schema_version": 1,
        "workflow": {
            "name": "candidate_statistical_validation",
            "version": 1,
        },
    }
    validation_provenance_path.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "run_id": compute_research_run_id(
                    validation_identity
                ),
                "identity": validation_identity,
            }
        )
        + "\n",
        encoding="utf-8",
    )

    return {
        "selection": selection_path,
        "canonical": canonical_path,
        "clusters": clusters_path,
        "config": config_path,
        "validation_provenance": (
            validation_provenance_path
        ),
    }


def _sha256(path: Path) -> str:
    return hashlib.sha256(
        path.read_bytes()
    ).hexdigest()


def test_runner_writes_lineage_and_deterministic_provenance(
    tmp_path: Path,
) -> None:
    paths = _write_inputs(tmp_path)
    output_path = tmp_path / "lineage.csv"

    completed = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--selection-report",
            str(paths["selection"]),
            "--canonical-patterns",
            str(paths["canonical"]),
            "--clusters",
            str(paths["clusters"]),
            "--candidate-config",
            str(paths["config"]),
            "--validation-provenance",
            str(paths["validation_provenance"]),
            "--output",
            str(output_path),
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, (
        completed.stderr
    )

    sidecar_path = output_path.with_suffix(
        ".provenance.json"
    )
    assert output_path.exists()
    assert sidecar_path.exists()

    result = pd.read_csv(output_path)
    assert len(result) == 2
    assert set(result["membership_status"]) == {
        "matched",
        "no_canonical_pattern",
    }

    validation_provenance = json.loads(
        paths["validation_provenance"].read_text(
            encoding="utf-8"
        )
    )
    expected_identity = {
        "schema_version": 1,
        "workflow": {
            "name": (
                "candidate_canonical_pattern_lineage"
            ),
            "version": 1,
        },
        "code": {
            "git_commit": subprocess.run(
                ["git", "rev-parse", "HEAD"],
                check=True,
                capture_output=True,
                text=True,
            ).stdout.strip(),
        },
        "inputs": {
            "selection_report": {
                "sha256": _sha256(
                    paths["selection"]
                ),
            },
            "canonical_patterns": {
                "sha256": _sha256(
                    paths["canonical"]
                ),
            },
            "clusters": {
                "sha256": _sha256(
                    paths["clusters"]
                ),
            },
            "candidate_config": {
                "sha256": _sha256(
                    paths["config"]
                ),
            },
            "validation_provenance": {
                "sha256": _sha256(
                    paths["validation_provenance"]
                ),
                "run_id": validation_provenance[
                    "run_id"
                ],
            },
        },
        "parameters": {
            "base_filters": {
                "atr_regime": "high",
            },
            "membership_semantics": (
                "normalized_pattern_subset_of_"
                "normalized_candidate"
            ),
            "no_match_policy": "explicit_row",
            "output_sort_version": 1,
        },
    }

    provenance = json.loads(
        sidecar_path.read_text(
            encoding="utf-8"
        )
    )
    assert provenance == {
        "schema_version": 1,
        "run_id": compute_research_run_id(
            expected_identity
        ),
        "identity": expected_identity,
    }

    prohibited_identity_fields = {
        "path",
        "timestamp",
        "hostname",
        "environment",
        "output_sha256",
        "row_count",
    }
    serialized = json.dumps(
        provenance["identity"]
    )
    assert all(
        field not in serialized
        for field in prohibited_identity_fields
    )


def test_runner_rejects_invalid_validation_provenance(
    tmp_path: Path,
) -> None:
    paths = _write_inputs(tmp_path)
    output_path = tmp_path / "lineage.csv"
    paths["validation_provenance"].write_text(
        json.dumps(
            {
                "schema_version": 1,
                "run_id": "sha256:" + "0" * 64,
                "identity": {
                    "schema_version": 1,
                },
            }
        ),
        encoding="utf-8",
    )

    completed = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--selection-report",
            str(paths["selection"]),
            "--canonical-patterns",
            str(paths["canonical"]),
            "--clusters",
            str(paths["clusters"]),
            "--candidate-config",
            str(paths["config"]),
            "--validation-provenance",
            str(paths["validation_provenance"]),
            "--output",
            str(output_path),
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode != 0
    assert "validation provenance run_id mismatch" in (
        completed.stderr
    )
    assert not output_path.exists()
    assert not output_path.with_suffix(
        ".provenance.json"
    ).exists()
