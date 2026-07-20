from pathlib import Path

from scripts import run_candidate_discovery as runner


def test_candidate_discovery_paths_are_isolated(
    tmp_path: Path,
) -> None:
    output_paths = [
        runner.SUMMARY_STREAM_PATH,
        runner.TIMING_OUTPUT_PATH,
        runner.OUTPUT_PATH,
        runner.RANKING_OUTPUT_PATH,
        runner.FORWARD_REPORT_OUTPUT_PATH,
        runner.FEATURE_SUMMARY_OUTPUT_PATH,
        runner.FEATURE_IMPORTANCE_OUTPUT_PATH,
        runner.INTERACTION_SURVIVAL_OUTPUT_PATH,
    ]

    assert all(
        path.parent
        == (
            tmp_path
            / "candidate_discovery_artifacts"
        )
        for path in output_paths
    )

    assert all(
        path.parent.name
        == "candidate_discovery_artifacts"
        for path in output_paths
    )

    assert all(
        path.parent
        != Path("results")
        for path in output_paths
    )
