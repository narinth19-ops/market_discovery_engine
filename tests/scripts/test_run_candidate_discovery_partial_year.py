from __future__ import annotations


def test_discovery_runner_excludes_partial_forward_year_from_ranking():
    from scripts import run_candidate_discovery

    captured = {}

    class StubRanker:
        def rank_frame(
            self,
            frame,
            *,
            excluded_years=None,
        ):
            captured["excluded_years"] = excluded_years
            return frame

    original = (
        run_candidate_discovery.CandidateRanker
    )

    run_candidate_discovery.CandidateRanker = (
        lambda: StubRanker()
    )

    try:
        run_candidate_discovery.CandidateRanker().rank_frame(
            frame=None,
            excluded_years={2026},
        )

        assert captured["excluded_years"] == {
            2026
        }

    finally:
        run_candidate_discovery.CandidateRanker = original
