from pathlib import Path

import pytest


DISCOVERY_OUTPUT_PATHS = {
    "SUMMARY_STREAM_PATH": ".candidate_discovery_summaries.csv",
    "TIMING_OUTPUT_PATH": "candidate_discovery_timing.csv",
    "OUTPUT_PATH": "candidate_discovery_walk_forward.csv",
    "RANKING_OUTPUT_PATH": "candidate_discovery_ranking.csv",
    "FORWARD_REPORT_OUTPUT_PATH": (
        "candidate_discovery_forward_report.csv"
    ),
    "FEATURE_SUMMARY_OUTPUT_PATH": "candidate_feature_summary.csv",
    "FEATURE_IMPORTANCE_OUTPUT_PATH": (
        "candidate_feature_importance.csv"
    ),
    "INTERACTION_SURVIVAL_OUTPUT_PATH": (
        "interaction_survival_report.csv"
    ),
}


@pytest.fixture(autouse=True)
def isolate_candidate_discovery_artifacts(
    request,
    monkeypatch,
    tmp_path: Path,
) -> None:
    runner = getattr(
        request.module,
        "runner",
        None,
    )

    if runner is None:
        return

    if getattr(
        runner,
        "__name__",
        None,
    ) != "scripts.run_candidate_discovery":
        return

    artifact_dir = (
        tmp_path
        / "candidate_discovery_artifacts"
    )
    artifact_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    for attribute, filename in (
        DISCOVERY_OUTPUT_PATHS.items()
    ):
        monkeypatch.setattr(
            runner,
            attribute,
            artifact_dir / filename,
        )
