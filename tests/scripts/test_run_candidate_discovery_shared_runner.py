from pathlib import Path


def test_main_delegates_to_shared_runner(
    monkeypatch,
) -> None:
    import scripts.run_candidate_discovery as runner

    source = object()
    received = []

    monkeypatch.setattr(
        runner,
        "load_candidate_source",
        lambda: source,
    )

    monkeypatch.setattr(
        runner,
        "run_candidate_discovery",
        lambda **kwargs: received.append(
            kwargs
        ),
        raising=False,
    )

    runner.main()

    assert received == [
        {
            "candidate_source": source,
            "output_path": runner.OUTPUT_PATH,
            "exclusion_output_path": (
                runner.EXCLUSION_OUTPUT_PATH
            ),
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
