from __future__ import annotations

import scripts.run_candidate_discovery as runner


def test_load_candidate_source_passes_signal_filters_as_base_filters(
    monkeypatch,
) -> None:

    received = {}

    class FakeConfig:
        dimensions = {
            "session": ["Asia"]
        }
        include_single_dimension = True
        max_depth = 1
        signal_filters = [
            {
                "name": "atr_regime",
                "params": {
                    "dimension": "atr_regime",
                    "value": "high",
                },
            }
        ]

    monkeypatch.setattr(
        runner,
        "CandidateDiscoveryConfigLoader",
        lambda: type(
            "Loader",
            (),
            {
                "load": lambda self, path: FakeConfig()
            },
        )(),
    )

    def fake_create(
        **kwargs,
    ):
        received.update(kwargs)
        return object()

    monkeypatch.setattr(
        runner,
        "create_discovery_candidate_source",
        fake_create,
    )

    runner.load_candidate_source()

    assert received["base_filters"] == {
        "atr_regime": "high",
    }
