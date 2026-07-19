from __future__ import annotations

from pathlib import Path
import json
import sys

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(
        0,
        str(PROJECT_ROOT),
    )

from src.research.artifacts.baseline_snapshot_builder import (
    BaselineSnapshotBuilder,
)


def _get_git_commit() -> str:
    import subprocess

    return (
        subprocess.check_output(
            [
                "git",
                "rev-parse",
                "HEAD",
            ],
            text=True,
        )
        .strip()
    )


def run(
    *,
    edge_registry_path: Path,
    property_registry_path: Path,
    output_path: Path,
):
    edge_registry = pd.read_csv(
        edge_registry_path
    )

    property_registry = pd.read_csv(
        property_registry_path
    )

    snapshot = (
        BaselineSnapshotBuilder()
        .build(
            dataset="XAUUSD",
            coverage="2015-2026",
            validated_edge_count=len(
                edge_registry
            ),
            market_property_count=len(
                property_registry
            ),
            quality_status="ACCEPTED",
            git_commit=_get_git_commit(),
        )
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path.write_text(
        json.dumps(
            snapshot.to_dict(),
            indent=2,
        )
    )

    return snapshot


def main() -> None:
    project_root = Path(
        __file__
    ).resolve().parents[1]

    snapshot = run(
        edge_registry_path=(
            project_root
            / "results"
            / "validated_edge_registry.csv"
        ),
        property_registry_path=(
            project_root
            / "results"
            / "validated_market_properties_registry.csv"
        ),
        output_path=(
            project_root
            / "results"
            / "baseline_snapshot.json"
        ),
    )

    print(
        "Baseline snapshot generated"
    )
    print(
        snapshot
    )


if __name__ == "__main__":
    main()
