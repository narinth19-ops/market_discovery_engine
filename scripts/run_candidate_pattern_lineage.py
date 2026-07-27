from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(
        0,
        str(PROJECT_ROOT),
    )


from src.research.analysis.candidate_pattern_lineage_builder import (
    CandidatePatternLineageBuilder,
)
from src.research.candidate.config import (
    CandidateDiscoveryConfigLoader,
)
from src.research.candidate.defaults import (
    signal_filters_to_base_filters,
)
from src.research.provenance.canonical import (
    compute_research_run_id,
)


DEFAULT_CANDIDATE_CONFIG_PATH = (
    PROJECT_ROOT
    / "configs"
    / "research"
    / "candidate_discovery.yaml"
)
DEFAULT_SELECTION_REPORT_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_edge_selection_report.csv"
)
DEFAULT_CANONICAL_PATTERNS_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_edge_canonical_patterns.csv"
)
DEFAULT_CLUSTERS_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_edge_clusters.csv"
)
DEFAULT_VALIDATION_PROVENANCE_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_edge_report.provenance.json"
)
DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_edge_candidate_pattern_lineage.csv"
)


def hash_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as source:
        for chunk in iter(
            lambda: source.read(1024 * 1024),
            b"",
        ):
            digest.update(chunk)
    return digest.hexdigest()


def get_git_commit() -> str:
    return subprocess.run(
        [
            "git",
            "rev-parse",
            "HEAD",
        ],
        check=True,
        capture_output=True,
        text=True,
        cwd=PROJECT_ROOT,
    ).stdout.strip()


def load_validation_provenance(
    path: str | Path,
) -> dict:
    provenance = json.loads(
        Path(path).read_text(
            encoding="utf-8"
        )
    )
    identity = provenance.get("identity")
    run_id = provenance.get("run_id")
    if not isinstance(identity, dict) or not isinstance(
        run_id,
        str,
    ):
        raise ValueError(
            "validation provenance must contain "
            "identity and run_id"
        )
    if run_id != compute_research_run_id(identity):
        raise ValueError(
            "validation provenance run_id mismatch"
        )
    return provenance


def build_provenance_identity(
    *,
    selection_report_path: Path,
    canonical_patterns_path: Path,
    clusters_path: Path,
    candidate_config_path: Path,
    validation_provenance_path: Path,
    validation_run_id: str,
    base_filters: dict[str, object],
) -> dict:
    return {
        "schema_version": 1,
        "workflow": {
            "name": (
                "candidate_canonical_pattern_lineage"
            ),
            "version": 1,
        },
        "code": {
            "git_commit": get_git_commit(),
        },
        "inputs": {
            "selection_report": {
                "sha256": hash_file(
                    selection_report_path
                ),
            },
            "canonical_patterns": {
                "sha256": hash_file(
                    canonical_patterns_path
                ),
            },
            "clusters": {
                "sha256": hash_file(
                    clusters_path
                ),
            },
            "candidate_config": {
                "sha256": hash_file(
                    candidate_config_path
                ),
            },
            "validation_provenance": {
                "sha256": hash_file(
                    validation_provenance_path
                ),
                "run_id": validation_run_id,
            },
        },
        "parameters": {
            "base_filters": {
                key: base_filters[key]
                for key in sorted(base_filters)
            },
            "membership_semantics": (
                "normalized_pattern_subset_of_"
                "normalized_candidate"
            ),
            "no_match_policy": "explicit_row",
            "output_sort_version": 1,
        },
    }


def run(
    *,
    selection_report_path: str | Path = (
        DEFAULT_SELECTION_REPORT_PATH
    ),
    canonical_patterns_path: str | Path = (
        DEFAULT_CANONICAL_PATTERNS_PATH
    ),
    clusters_path: str | Path = DEFAULT_CLUSTERS_PATH,
    candidate_config_path: str | Path = (
        DEFAULT_CANDIDATE_CONFIG_PATH
    ),
    validation_provenance_path: str | Path = (
        DEFAULT_VALIDATION_PROVENANCE_PATH
    ),
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> pd.DataFrame:
    selection_report_path = Path(
        selection_report_path
    )
    canonical_patterns_path = Path(
        canonical_patterns_path
    )
    clusters_path = Path(clusters_path)
    candidate_config_path = Path(
        candidate_config_path
    )
    validation_provenance_path = Path(
        validation_provenance_path
    )
    output_path = Path(output_path)

    validation_provenance = (
        load_validation_provenance(
            validation_provenance_path
        )
    )
    config = CandidateDiscoveryConfigLoader().load(
        candidate_config_path
    )
    base_filters = signal_filters_to_base_filters(
        config.signal_filters
    )

    result = CandidatePatternLineageBuilder(
        base_filters=base_filters,
    ).build(
        selection_report=pd.read_csv(
            selection_report_path
        ),
        canonical_patterns=pd.read_csv(
            canonical_patterns_path
        ),
        clusters=pd.read_csv(
            clusters_path
        ),
    )

    identity = build_provenance_identity(
        selection_report_path=selection_report_path,
        canonical_patterns_path=canonical_patterns_path,
        clusters_path=clusters_path,
        candidate_config_path=candidate_config_path,
        validation_provenance_path=(
            validation_provenance_path
        ),
        validation_run_id=validation_provenance[
            "run_id"
        ],
        base_filters=base_filters,
    )
    provenance = {
        "schema_version": 1,
        "run_id": compute_research_run_id(
            identity
        ),
        "identity": identity,
    }

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )
    sidecar_path = output_path.with_suffix(
        ".provenance.json"
    )
    csv_temp: Path | None = None
    sidecar_temp: Path | None = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            dir=output_path.parent,
            prefix=f".{output_path.name}.",
            suffix=".tmp",
            delete=False,
        ) as target:
            csv_temp = Path(target.name)
            result.to_csv(
                target,
                index=False,
            )

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=sidecar_path.parent,
            prefix=f".{sidecar_path.name}.",
            suffix=".tmp",
            delete=False,
        ) as target:
            sidecar_temp = Path(target.name)
            target.write(
                json.dumps(
                    provenance,
                    indent=2,
                )
                + "\n"
            )

        os.replace(
            csv_temp,
            output_path,
        )
        csv_temp = None
        os.replace(
            sidecar_temp,
            sidecar_path,
        )
        sidecar_temp = None
    finally:
        for temporary_path in (
            csv_temp,
            sidecar_temp,
        ):
            if (
                temporary_path is not None
                and temporary_path.exists()
            ):
                temporary_path.unlink()

    return result


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Build descriptive candidate-to-canonical-"
            "pattern-to-cluster lineage."
        )
    )
    parser.add_argument(
        "--selection-report",
        type=Path,
        default=DEFAULT_SELECTION_REPORT_PATH,
    )
    parser.add_argument(
        "--canonical-patterns",
        type=Path,
        default=DEFAULT_CANONICAL_PATTERNS_PATH,
    )
    parser.add_argument(
        "--clusters",
        type=Path,
        default=DEFAULT_CLUSTERS_PATH,
    )
    parser.add_argument(
        "--candidate-config",
        type=Path,
        default=DEFAULT_CANDIDATE_CONFIG_PATH,
    )
    parser.add_argument(
        "--validation-provenance",
        type=Path,
        default=DEFAULT_VALIDATION_PROVENANCE_PATH,
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_PATH,
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = run(
        selection_report_path=args.selection_report,
        canonical_patterns_path=args.canonical_patterns,
        clusters_path=args.clusters,
        candidate_config_path=args.candidate_config,
        validation_provenance_path=(
            args.validation_provenance
        ),
        output_path=args.output,
    )
    print(
        "Candidate-pattern-cluster lineage generated:"
    )
    print(args.output)
    print(f"Rows: {len(result)}")
    print(
        "Candidates: "
        f"{result['candidate'].nunique()}"
    )


if __name__ == "__main__":
    main()
