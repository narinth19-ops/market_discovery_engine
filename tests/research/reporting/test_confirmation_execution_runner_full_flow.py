from __future__ import annotations


def test_confirmation_execution_runner_full_flow() -> None:
    from src.research.reporting.confirmation_execution_runner import (
        ConfirmationExecutionRunner,
    )

    calls = []

    class Runtime:
        def execute(self, **kwargs):
            calls.append("runtime")
            return "runtime-result"

    class Publication:
        def execute(self, value):
            calls.append("publication")
            return "publication-result"

    class Release:
        def execute(self, value):
            calls.append("release")
            return "release-result"

    runner = ConfirmationExecutionRunner(
        execution_runtime=Runtime(),
        publication_execution=Publication(),
        release_execution=Release(),
    )

    result = runner.run(
        request={
            "candidate_manifest_identity": "sha256:" + "1" * 64,
            "execution_contract_identity": "sha256:" + "2" * 64,
            "future_input_identity": "sha256:" + "3" * 64,
        }
    )

    assert calls == [
        "runtime",
        "publication",
        "release",
    ]

    assert result == "release-result"
