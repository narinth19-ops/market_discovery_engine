from __future__ import annotations

import scripts.run_candidate_discovery as runner


def test_main_passes_signal_filters_to_pipeline(
    monkeypatch,
) -> None:

    received = {}

    def fake_build_pipeline(
        signal_filter_config=None,
    ):
        received["filters"] = signal_filter_config
        return object()

    monkeypatch.setattr(
        runner,
        "build_pipeline",
        fake_build_pipeline,
    )

    monkeypatch.setattr(
        runner,
        "iter_observation_cache",
        lambda: iter(()),
    )

    monkeypatch.setattr(
        runner,
        "load_candidate_source",
        lambda: object(),
    )

    monkeypatch.setattr(
        runner,
        "CandidateDiscoveryConfigLoader",
        lambda: None,
    )

