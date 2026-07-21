from pathlib import Path


def test_main_loads_manifest_and_calls_shared_runner(
    monkeypatch,
    tmp_path: Path,
) -> None:
    import scripts.run_focused_candidate_discovery as runner

    manifest_path = tmp_path / "focused_manifest.csv"
    candidate_source = object()
    received = []

    class FakeLoader:
        def load(self, path: Path):
            assert path == manifest_path
            return ["candidate-a"]

    monkeypatch.setattr(
        runner,
        "FocusedCandidateManifestLoader",
        lambda: FakeLoader(),
    )
    monkeypatch.setattr(
        runner,
        "create_static_candidate_source",
        lambda candidates: candidate_source,
    )
    monkeypatch.setattr(
        runner,
        "run_candidate_discovery",
        lambda **kwargs: received.append(kwargs),
    )
    monkeypatch.setattr(
        runner,
        "MANIFEST_PATH",
        manifest_path,
    )

    runner.main()

    assert received == [
        {
            "candidate_source": candidate_source,
            "output_path": runner.OUTPUT_PATH,
            "summary_stream_path": runner.SUMMARY_STREAM_PATH,
            "timing_output_path": runner.TIMING_OUTPUT_PATH,
            "ranking_output_path": runner.RANKING_OUTPUT_PATH,
            "forward_report_output_path": (
                runner.FORWARD_REPORT_OUTPUT_PATH
            ),
            "feature_summary_output_path": (
                runner.FEATURE_SUMMARY_OUTPUT_PATH
            ),
            "feature_importance_output_path": (
                runner.FEATURE_IMPORTANCE_OUTPUT_PATH
            ),
            "interaction_survival_output_path": (
                runner.INTERACTION_SURVIVAL_OUTPUT_PATH
            ),
        }
    ]
