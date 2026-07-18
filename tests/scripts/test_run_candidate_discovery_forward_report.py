from __future__ import annotations

import pandas as pd


def test_forward_report_path_is_exported():
    from scripts import run_candidate_discovery

    assert hasattr(
        run_candidate_discovery,
        "FORWARD_REPORT_OUTPUT_PATH",
    )


def test_discovery_runner_has_forward_report_builder():
    from scripts import run_candidate_discovery

    assert hasattr(
        run_candidate_discovery,
        "CandidateForwardReporter",
    )
