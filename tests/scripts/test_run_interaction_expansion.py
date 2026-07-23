from __future__ import annotations

from pathlib import Path

import pandas as pd

from scripts.run_interaction_expansion import run


def test_run_writes_candidate_expansion_csv(
    tmp_path: Path,
) -> None:
    stability_path = tmp_path / "candidate_stability.csv"
    summary_path = tmp_path / "three_way_interaction_summary.csv"
    output_path = tmp_path / "candidate_expansion.csv"
    config_path = tmp_path / "candidate_discovery.yaml"

    candidate_stability = pd.DataFrame(
        {
            "candidate": [
                "session=London",
                "weekday=Monday",
                "atr_regime=high",
                "month=January",
                "month=February",
                (
                    "session=London__weekday=Monday"
                    "__atr_regime=high"
                ),
            ],
            "stability_score": [
                0.60,
                0.55,
                0.70,
                0.40,
                0.35,
                0.90,
            ],
        }
    )

    three_way_summary = pd.DataFrame(
        {
            "candidate": [
                (
                    "session=London__weekday=Monday"
                    "__atr_regime=high"
                ),
            ],
            "rank": [1],
            "stability_score": [0.90],
        }
    )

    config_path.write_text(
        """
candidate_discovery:
  dimensions:
    month:
      - January
      - February
"""
    )

    candidate_stability.to_csv(
        stability_path,
        index=False,
    )

    three_way_summary.to_csv(
        summary_path,
        index=False,
    )

    result = run(
        candidate_stability_path=stability_path,
        three_way_summary_path=summary_path,
        output_path=output_path,
        max_base_candidates=10,
        config_path=config_path,
    )

    assert output_path.exists()

    written = pd.read_csv(output_path)

    expected_candidates = {
        (
            "atr_regime=high__month=January"
            "__session=London__weekday=Monday"
        ),
        (
            "atr_regime=high__month=February"
            "__session=London__weekday=Monday"
        ),
    }

    assert set(result["candidate"]) == expected_candidates
    assert set(written["candidate"]) == expected_candidates


def test_run_selector_mode_writes_proposals_and_targeted_expansion(
    tmp_path: Path,
    monkeypatch,
) -> None:
    import scripts.run_interaction_expansion as runner_module

    registry_path = (
        tmp_path / "validated_edge_registry.csv"
    )
    canonical_path = (
        tmp_path
        / "validated_edge_canonical_patterns.csv"
    )
    clusters_path = (
        tmp_path / "validated_edge_clusters.csv"
    )
    contribution_path = (
        tmp_path
        / "feature_contribution_report.csv"
    )
    robustness_path = (
        tmp_path
        / "validated_edge_robustness_ranking.csv"
    )
    proposals_output_path = (
        tmp_path
        / "expansion_candidate_proposals.csv"
    )
    output_path = (
        tmp_path / "candidate_expansion.csv"
    )
    config_path = (
        tmp_path / "candidate_discovery.yaml"
    )

    registry = pd.DataFrame(
        {
            "edge_id": ["EDGE_0001"],
            "candidate": [
                (
                    "atr_regime=high"
                    "__pdh_distance_bucket=above"
                    "__session=Asia"
                )
            ],
        }
    )

    canonical_patterns = pd.DataFrame(
        {
            "canonical_rank": [1],
            "pattern": [
                (
                    "pdh_distance_bucket=above"
                    "__session=Asia"
                )
            ],
        }
    )

    clusters = pd.DataFrame(
        {
            "cluster_id": ["CLUSTER_0001"],
            "canonical_rank": [1],
            "pattern": [
                (
                    "pdh_distance_bucket=above"
                    "__session=Asia"
                )
            ],
        }
    )

    feature_contribution = pd.DataFrame(
        {
            "feature_family": [
                "breakout_strength_bucket"
            ],
            "feature_value": ["Q4"],
            "candidate_count": [10],
            "validated_count": [5],
            "validated_ratio": [0.50],
            "mean_effect_size": [0.01],
            "mean_profit_factor": [1.05],
            "mean_r": [0.02],
            "mean_stability_score": [0.70],
            "mean_robustness_score": [0.70],
            "dominance_score": [0.65],
            "classification": [
                "relative_alpha"
            ],
        }
    )

    robustness_ranking = pd.DataFrame(
        {
            "robustness_rank": [1],
            "edge_id": ["EDGE_0001"],
            "candidate": [
                (
                    "atr_regime=high"
                    "__pdh_distance_bucket=above"
                    "__session=Asia"
                )
            ],
            "composite_robustness_score": [0.72],
        }
    )

    registry.to_csv(
        registry_path,
        index=False,
    )
    canonical_patterns.to_csv(
        canonical_path,
        index=False,
    )
    clusters.to_csv(
        clusters_path,
        index=False,
    )
    feature_contribution.to_csv(
        contribution_path,
        index=False,
    )
    robustness_ranking.to_csv(
        robustness_path,
        index=False,
    )

    config_path.write_text(
        """
candidate_discovery:
  dimensions:
    breakout_strength_bucket:
      - Q1
      - Q4
    weekday:
      - Monday
      - Wednesday
"""
    )

    proposals = pd.DataFrame(
        {
            "proposal_rank": [1],
            "candidate": [
                (
                    "atr_regime=high"
                    "__pdh_distance_bucket=above"
                    "__session=Asia"
                )
            ],
            "priority_score": [0.71],
            "robustness_rank": [1],
            "composite_robustness_score": [0.72],
            "cluster_id": ["CLUSTER_0001"],
            "canonical_rank": [1],
            "recommended_dimension": [
                "breakout_strength_bucket"
            ],
            "recommended_value": ["Q4"],
            "contribution_score": [0.65],
            "selection_reason": [
                (
                    "robust_canonical_cluster_"
                    "contribution"
                )
            ],
        }
    )

    expanded = pd.DataFrame(
        {
            "candidate": [
                (
                    "atr_regime=high"
                    "__pdh_distance_bucket=above"
                    "__session=Asia"
                    "__breakout_strength_bucket=Q4"
                )
            ],
            "expanded_filter": [
                {
                    "atr_regime": "high",
                    "pdh_distance_bucket": "above",
                    "session": "Asia",
                    "breakout_strength_bucket": "Q4",
                }
            ],
            "base_candidate": [
                (
                    "atr_regime=high"
                    "__pdh_distance_bucket=above"
                    "__session=Asia"
                )
            ],
            "added_dimension": [
                "breakout_strength_bucket"
            ],
            "added_value": ["Q4"],
            "base_rank": [1],
            "base_stability_score": [0.71],
        }
    )

    calls: dict[str, object] = {}

    class FakeSelector:
        def __init__(
            self,
            *,
            config,
        ) -> None:
            calls["selector_config"] = config

        def select(
            self,
            *,
            registry,
            canonical_patterns,
            clusters,
            feature_contribution,
            robustness_ranking,
            dimension_universe,
        ) -> pd.DataFrame:
            calls["registry"] = registry
            calls["canonical_patterns"] = (
                canonical_patterns
            )
            calls["clusters"] = clusters
            calls["feature_contribution"] = (
                feature_contribution
            )
            calls["robustness_ranking"] = (
                robustness_ranking
            )
            calls["dimension_universe"] = (
                dimension_universe
            )

            return proposals.copy()

    class FakeExpander:
        def __init__(
            self,
            config,
        ) -> None:
            calls["expander_config"] = config

        def expand_selected_proposals(
            self,
            *,
            proposals,
        ) -> pd.DataFrame:
            calls["proposals"] = proposals

            return expanded.copy()

    monkeypatch.setattr(
        runner_module,
        "ExpansionCandidateSelector",
        FakeSelector,
        raising=False,
    )
    monkeypatch.setattr(
        runner_module,
        "InteractionExpander",
        FakeExpander,
    )

    result = runner_module.run(
        use_selector=True,
        registry_path=registry_path,
        canonical_patterns_path=canonical_path,
        clusters_path=clusters_path,
        feature_contribution_path=(
            contribution_path
        ),
        robustness_ranking_path=robustness_path,
        proposals_output_path=(
            proposals_output_path
        ),
        output_path=output_path,
        max_base_candidates=12,
        config_path=config_path,
    )

    assert output_path.exists()
    assert proposals_output_path.exists()

    pd.testing.assert_frame_equal(
        result.reset_index(drop=True),
        expanded.reset_index(drop=True),
    )

    written_proposals = pd.read_csv(
        proposals_output_path
    )

    pd.testing.assert_frame_equal(
        written_proposals,
        proposals,
        check_dtype=False,
    )

    assert calls["dimension_universe"] == {
        "breakout_strength_bucket": (
            "Q1",
            "Q4",
        ),
        "weekday": (
            "Monday",
            "Wednesday",
        ),
    }

    pd.testing.assert_frame_equal(
        calls["proposals"],
        proposals,
    )

    assert (
        calls[
            "selector_config"
        ].max_parent_candidates
        == 12
    )
