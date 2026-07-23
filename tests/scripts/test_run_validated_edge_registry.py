from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pandas as pd


SCRIPT = Path(
    "scripts/run_validated_edge_registry.py"
)


def _ranking() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "candidate": (
                    "pdl_distance_bucket=above"
                    "__atr_regime=high"
                ),
                "years_tested": 10,
                "total_trades": 15_000,
                "mean_profit_factor": 1.08,
                "median_profit_factor": 1.07,
                "mean_r": 0.04,
                "profitable_years": 9,
                "consistency": 0.9,
                "robustness_score": 100.0,
            },
            {
                "candidate": (
                    "breakout_strength_bucket=Q4"
                    "__atr_regime=high"
                ),
                "years_tested": 10,
                "total_trades": 20_000,
                "mean_profit_factor": 1.10,
                "median_profit_factor": 1.09,
                "mean_r": 0.05,
                "profitable_years": 10,
                "consistency": 1.0,
                "robustness_score": 200.0,
            },
        ]
    )


def _validation() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "candidate": (
                    "atr_regime=high"
                    "__pdl_distance_bucket=above"
                ),
                "sample_size": 1100,
                "mean_return": 0.04,
                "effect_size": 0.03,
                "statistical_power": 1.0,
                "p_value": 0.0001,
                "adjusted_p_value": 0.001,
                "is_significant": True,
            },
            {
                "candidate": (
                    "atr_regime=high"
                    "__breakout_strength_bucket=Q4"
                ),
                "sample_size": 2200,
                "mean_return": 0.05,
                "effect_size": 0.04,
                "statistical_power": 1.0,
                "p_value": 0.00001,
                "adjusted_p_value": 0.0001,
                "is_significant": True,
            },
        ]
    )


def _forward() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "candidate": (
                    "pdl_distance_bucket=above"
                    "__atr_regime=high"
                ),
                "count": 1_500,
                "mean_r": -0.01,
                "median_r": 0.02,
                "win_rate": 0.52,
                "profit_factor": 1.06,
                "test_year": 2026,
            },
            {
                "candidate": (
                    "breakout_strength_bucket=Q4"
                    "__atr_regime=high"
                ),
                "count": 2_000,
                "mean_r": 0.04,
                "median_r": 0.03,
                "win_rate": 0.53,
                "profit_factor": 1.08,
                "test_year": 2026,
            },
        ]
    )


def _stability() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "candidate": (
                    "atr_regime=high"
                    "__pdl_distance_bucket=above"
                ),
                "fold_count": 11,
                "positive_fold_count": 10,
                "positive_fold_ratio": 10 / 11,
                "mean_outcome": 0.03,
                "median_outcome": 0.03,
                "outcome_std": 0.01,
                "worst_fold_outcome": -0.001,
                "fold_coverage_ratio": 11 / 12,
                "stability_score": 10 / 12,
            },
            {
                "candidate": (
                    "atr_regime=high"
                    "__breakout_strength_bucket=Q4"
                ),
                "fold_count": 11,
                "positive_fold_count": 11,
                "positive_fold_ratio": 1.0,
                "mean_outcome": 0.04,
                "median_outcome": 0.04,
                "outcome_std": 0.01,
                "worst_fold_outcome": 0.01,
                "fold_coverage_ratio": 11 / 12,
                "stability_score": 11 / 12,
            },
        ]
    )


def _survival() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "candidate": (
                    "pdl_distance_bucket=above"
                    "__atr_regime=high"
                ),
                "years": 11,
                "rows": 11,
                "mean_r": 0.03,
                "mean_r_std": 0.01,
                "avg_profit_factor": 1.06,
                "min_profit_factor": 0.99,
                "robustness_score": 11.0,
            },
            {
                "candidate": (
                    "breakout_strength_bucket=Q4"
                    "__atr_regime=high"
                ),
                "years": 11,
                "rows": 11,
                "mean_r": 0.04,
                "mean_r_std": 0.01,
                "avg_profit_factor": 1.08,
                "min_profit_factor": 1.01,
                "robustness_score": 12.0,
            },
        ]
    )


def _write_inputs(
    directory: Path,
) -> dict[str, Path]:
    paths = {
        "ranking": directory / "ranking.csv",
        "validation": directory / "validation.csv",
        "forward": directory / "forward.csv",
        "stability": directory / "stability.csv",
        "survival": directory / "survival.csv",
    }

    _ranking().to_csv(
        paths["ranking"],
        index=False,
    )
    _validation().to_csv(
        paths["validation"],
        index=False,
    )
    _forward().to_csv(
        paths["forward"],
        index=False,
    )
    _stability().to_csv(
        paths["stability"],
        index=False,
    )
    _survival().to_csv(
        paths["survival"],
        index=False,
    )

    return paths


def test_runner_writes_reproducible_registry(
    tmp_path: Path,
) -> None:
    paths = _write_inputs(
        tmp_path
    )

    output_path = (
        tmp_path
        / "validated_edge_registry.csv"
    )

    completed = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--ranking",
            str(paths["ranking"]),
            "--validation",
            str(paths["validation"]),
            "--forward",
            str(paths["forward"]),
            "--stability",
            str(paths["stability"]),
            "--survival",
            str(paths["survival"]),
            "--output",
            str(output_path),
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, (
        completed.stderr
    )

    assert output_path.exists()

    result = pd.read_csv(
        output_path
    )

    assert result["edge_id"].tolist() == [
        "EDGE_001",
    ]

    assert result["candidate"].tolist() == [
        (
            "atr_regime=high"
            "__breakout_strength_bucket=Q4"
        ),
    ]

    assert "family" not in result.columns

    expected_companion_outputs = [
        (
            tmp_path
            / "validated_edge_selection_report.csv"
        ),
        (
            tmp_path
            / "validated_edge_selection_summary.csv"
        ),
        (
            tmp_path
            / "validated_edge_failure_summary.csv"
        ),
        (
            tmp_path
            / "validated_edge_pattern_summary.csv"
        ),
        (
            tmp_path
            / "validated_edge_pattern_ranking.csv"
        ),
        (
            tmp_path
            / "validated_edge_pattern_dominance.csv"
        ),
        (
            tmp_path
            / "validated_edge_canonical_patterns.csv"
        ),
    ]

    assert all(
        companion.exists()
        for companion
        in expected_companion_outputs
    )


def test_runner_writes_selection_report(
    tmp_path: Path,
) -> None:
    paths = _write_inputs(
        tmp_path
    )

    output_path = (
        tmp_path
        / "validated_edge_registry.csv"
    )

    selection_report_path = (
        tmp_path
        / "validated_edge_selection_report.csv"
    )

    completed = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--ranking",
            str(paths["ranking"]),
            "--validation",
            str(paths["validation"]),
            "--forward",
            str(paths["forward"]),
            "--stability",
            str(paths["stability"]),
            "--survival",
            str(paths["survival"]),
            "--output",
            str(output_path),
            "--selection-report-output",
            str(selection_report_path),
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, (
        completed.stderr
    )

    assert selection_report_path.exists()

    report = pd.read_csv(
        selection_report_path,
        keep_default_na=False,
    )

    assert report["candidate"].tolist() == [
        (
            "atr_regime=high"
            "__breakout_strength_bucket=Q4"
        ),
        (
            "atr_regime=high"
            "__pdl_distance_bucket=above"
        ),
    ]

    assert report["selected"].tolist() == [
        True,
        False,
    ]

    assert report["failed_rules"].tolist() == [
        "",
        "forward_mean_r",
    ]


def test_runner_writes_selection_summaries(
    tmp_path: Path,
) -> None:
    paths = _write_inputs(
        tmp_path
    )

    output_path = (
        tmp_path
        / "validated_edge_registry.csv"
    )

    selection_report_path = (
        tmp_path
        / "validated_edge_selection_report.csv"
    )

    selection_summary_path = (
        tmp_path
        / "validated_edge_selection_summary.csv"
    )

    failure_summary_path = (
        tmp_path
        / "validated_edge_failure_summary.csv"
    )

    completed = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--ranking",
            str(paths["ranking"]),
            "--validation",
            str(paths["validation"]),
            "--forward",
            str(paths["forward"]),
            "--stability",
            str(paths["stability"]),
            "--survival",
            str(paths["survival"]),
            "--output",
            str(output_path),
            "--selection-report-output",
            str(selection_report_path),
            "--selection-summary-output",
            str(selection_summary_path),
            "--failure-summary-output",
            str(failure_summary_path),
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, (
        completed.stderr
    )

    assert selection_summary_path.exists()
    assert failure_summary_path.exists()

    selection_summary = pd.read_csv(
        selection_summary_path
    )

    expected_selection_summary = pd.DataFrame(
        [
            {
                "metric": "total_candidates",
                "value": 2.0,
            },
            {
                "metric": "selected_candidates",
                "value": 1.0,
            },
            {
                "metric": "rejected_candidates",
                "value": 1.0,
            },
            {
                "metric": "selection_rate",
                "value": 0.5,
            },
        ]
    )

    pd.testing.assert_frame_equal(
        selection_summary,
        expected_selection_summary,
    )

    failure_summary = pd.read_csv(
        failure_summary_path
    )

    expected_failure_summary = pd.DataFrame(
        [
            {
                "failed_rule": "forward_mean_r",
                "rejected_candidates": 1,
                "rejected_ratio": 1.0,
            },
        ]
    )

    pd.testing.assert_frame_equal(
        failure_summary,
        expected_failure_summary,
    )


def test_runner_creates_output_parent_directory(
    tmp_path: Path,
) -> None:
    paths = _write_inputs(
        tmp_path
    )

    output_path = (
        tmp_path
        / "nested"
        / "results"
        / "validated_edge_registry.csv"
    )

    completed = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--ranking",
            str(paths["ranking"]),
            "--validation",
            str(paths["validation"]),
            "--forward",
            str(paths["forward"]),
            "--stability",
            str(paths["stability"]),
            "--survival",
            str(paths["survival"]),
            "--output",
            str(output_path),
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, (
        completed.stderr
    )

    assert output_path.exists()


def test_runner_fails_for_missing_input(
    tmp_path: Path,
) -> None:
    paths = _write_inputs(
        tmp_path
    )

    missing_path = (
        tmp_path
        / "missing_stability.csv"
    )

    completed = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--ranking",
            str(paths["ranking"]),
            "--validation",
            str(paths["validation"]),
            "--forward",
            str(paths["forward"]),
            "--stability",
            str(missing_path),
            "--survival",
            str(paths["survival"]),
            "--output",
            str(
                tmp_path
                / "validated_edge_registry.csv"
            ),
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode != 0
    assert (
        str(missing_path)
        in completed.stderr
    )


def test_runner_writes_pattern_summary(
    tmp_path: Path,
) -> None:
    paths = _write_inputs(
        tmp_path
    )

    output_path = (
        tmp_path
        / "validated_edge_registry.csv"
    )

    pattern_summary_path = (
        tmp_path
        / "validated_edge_pattern_summary.csv"
    )

    completed = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--ranking",
            str(paths["ranking"]),
            "--validation",
            str(paths["validation"]),
            "--forward",
            str(paths["forward"]),
            "--stability",
            str(paths["stability"]),
            "--survival",
            str(paths["survival"]),
            "--output",
            str(output_path),
            "--pattern-summary-output",
            str(pattern_summary_path),
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, (
        completed.stderr
    )

    assert pattern_summary_path.exists()

    pattern = pd.read_csv(
        pattern_summary_path
    )

    assert len(pattern) > 0

    assert {
        "pattern_size",
        "pattern",
        "validated_edges",
        "all_candidates",
        "validated_support",
        "candidate_support",
        "confidence",
        "lift",
        "mean_historical_r",
        "mean_historical_profit_factor",
        "mean_stability_score",
        "mean_effect_size",
    }.issubset(pattern.columns)


def test_runner_writes_pattern_ranking(
    tmp_path: Path,
) -> None:
    paths = _write_inputs(
        tmp_path
    )

    output_path = (
        tmp_path
        / "validated_edge_registry.csv"
    )

    pattern_summary_path = (
        tmp_path
        / "validated_edge_pattern_summary.csv"
    )

    pattern_ranking_path = (
        tmp_path
        / "validated_edge_pattern_ranking.csv"
    )

    completed = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--ranking",
            str(paths["ranking"]),
            "--validation",
            str(paths["validation"]),
            "--forward",
            str(paths["forward"]),
            "--stability",
            str(paths["stability"]),
            "--survival",
            str(paths["survival"]),
            "--output",
            str(output_path),
            "--pattern-summary-output",
            str(pattern_summary_path),
            "--pattern-ranking-output",
            str(pattern_ranking_path),
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, (
        completed.stderr
    )

    assert pattern_summary_path.exists()
    assert pattern_ranking_path.exists()

    result = pd.read_csv(
        pattern_ranking_path
    )

    assert result.columns.tolist() == [
        "pattern_rank",
        "pattern_size",
        "pattern",
        "validated_edges",
        "all_candidates",
        "validated_support",
        "candidate_support",
        "confidence",
        "lift",
        "base_validation_rate",
        "posterior_confidence",
        "posterior_lift",
        "support_reliability",
        "mean_historical_r",
        "mean_historical_profit_factor",
        "mean_stability_score",
        "mean_effect_size",
        "historical_r_gain",
        "profit_factor_gain",
        "stability_gain",
        "effect_size_gain",
        "confidence_score",
        "lift_score",
        "historical_r_gain_score",
        "profit_factor_gain_score",
        "stability_gain_score",
        "effect_size_gain_score",
        "pattern_score",
    ]

    assert result["pattern_rank"].tolist() == list(
        range(
            1,
            len(result) + 1,
        )
    )

    assert result["pattern_score"].is_monotonic_decreasing


def test_runner_writes_pattern_dominance(
    tmp_path: Path,
) -> None:
    paths = _write_inputs(
        tmp_path
    )

    output_path = (
        tmp_path
        / "validated_edge_registry.csv"
    )

    pattern_dominance_path = (
        tmp_path
        / "validated_edge_pattern_dominance.csv"
    )

    completed = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--ranking",
            str(paths["ranking"]),
            "--validation",
            str(paths["validation"]),
            "--forward",
            str(paths["forward"]),
            "--stability",
            str(paths["stability"]),
            "--survival",
            str(paths["survival"]),
            "--output",
            str(output_path),
            "--pattern-dominance-output",
            str(pattern_dominance_path),
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, (
        completed.stderr
    )

    assert pattern_dominance_path.exists()

    result = pd.read_csv(
        pattern_dominance_path
    )

    assert result.columns.tolist() == [
        "parent_pattern",
        "parent_pattern_size",
        "parent_pattern_rank",
        "child_pattern",
        "child_pattern_size",
        "child_pattern_rank",
        "added_dimensions",
        "validated_edges",
        "all_candidates",
        "posterior_confidence",
        "parent_posterior_confidence",
        "incremental_confidence_gain",
        "posterior_lift",
        "parent_posterior_lift",
        "incremental_lift_gain",
        "support_reliability",
        "pattern_score",
        "parent_pattern_score",
        "incremental_pattern_score_gain",
    ]

    assert result.empty

def test_runner_writes_canonical_patterns(
    tmp_path: Path,
) -> None:
    paths = _write_inputs(
        tmp_path
    )

    output_path = (
        tmp_path
        / "validated_edge_registry.csv"
    )

    canonical_pattern_path = (
        tmp_path
        / "validated_edge_canonical_patterns.csv"
    )

    completed = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--ranking",
            str(paths["ranking"]),
            "--validation",
            str(paths["validation"]),
            "--forward",
            str(paths["forward"]),
            "--stability",
            str(paths["stability"]),
            "--survival",
            str(paths["survival"]),
            "--output",
            str(output_path),
            "--canonical-pattern-output",
            str(canonical_pattern_path),
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, (
        completed.stderr
    )

    assert canonical_pattern_path.exists()

    result = pd.read_csv(
        canonical_pattern_path
    )

    assert result.columns.tolist() == [
        "canonical_rank",
        "pattern_rank",
        "pattern_size",
        "pattern",
        "selection_reason",
        "parent_pattern",
        "added_dimensions",
        "validated_edges",
        "all_candidates",
        "posterior_confidence",
        "posterior_lift",
        "support_reliability",
        "pattern_score",
        "incremental_confidence_gain",
        "incremental_lift_gain",
        "incremental_pattern_score_gain",
    ]

    assert result["canonical_rank"].tolist() == list(
        range(
            1,
            len(result) + 1,
        )
    )

    assert result["pattern_rank"].is_monotonic_increasing


def test_runner_writes_edge_clusters(
    tmp_path: Path,
) -> None:
    paths = _write_inputs(
        tmp_path
    )

    output_path = (
        tmp_path
        / "validated_edge_registry.csv"
    )

    edge_cluster_path = (
        tmp_path
        / "validated_edge_clusters.csv"
    )

    completed = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--ranking",
            str(paths["ranking"]),
            "--validation",
            str(paths["validation"]),
            "--forward",
            str(paths["forward"]),
            "--stability",
            str(paths["stability"]),
            "--survival",
            str(paths["survival"]),
            "--output",
            str(output_path),
            "--edge-cluster-output",
            str(edge_cluster_path),
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, (
        completed.stderr
    )

    assert edge_cluster_path.exists()

    result = pd.read_csv(
        edge_cluster_path
    )

    assert result.columns.tolist() == [
        "cluster_id",
        "canonical_rank",
        "pattern",
        "cluster_representative",
        "cluster_size",
        "similarity_to_representative",
    ]

    assert len(result) > 0

    assert result["cluster_id"].str.match(
        r"^CLUSTER_\d{4}$"
    ).all()

    assert result["canonical_rank"].is_monotonic_increasing

    representatives = result.loc[
        result["pattern"]
        == result["cluster_representative"]
    ]

    assert not representatives.empty

    assert (
        representatives[
            "similarity_to_representative"
        ]
        == 1.0
    ).all()

    expected_cluster_sizes = (
        result.groupby(
            "cluster_id"
        )["pattern"]
        .transform(
            "size"
        )
    )

    assert (
        result["cluster_size"]
        == expected_cluster_sizes
    ).all()


def test_runner_uses_configured_base_filters_for_canonical_identity(
    tmp_path: Path,
) -> None:
    paths = _write_inputs(
        tmp_path
    )

    config_path = (
        tmp_path
        / "candidate_discovery.yaml"
    )

    config_path.write_text(
        """
candidate_discovery:
  include_single_dimension: false
  max_depth: 3
  dimensions:
    atr_regime:
      - low
      - mid
      - high
    breakout_strength_bucket:
      - Q1
      - Q2
      - Q3
      - Q4
    pdl_distance_bucket:
      - below
      - near
      - above
  signal_filters:
    - name: atr_regime
      params:
        dimension: atr_regime
        value: high
""".strip()
        + "\n",
        encoding="utf-8",
    )

    output_path = (
        tmp_path
        / "validated_edge_registry.csv"
    )

    canonical_pattern_path = (
        tmp_path
        / "validated_edge_canonical_patterns.csv"
    )

    pattern_dominance_path = (
        tmp_path
        / "validated_edge_pattern_dominance.csv"
    )

    completed = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--ranking",
            str(paths["ranking"]),
            "--validation",
            str(paths["validation"]),
            "--forward",
            str(paths["forward"]),
            "--stability",
            str(paths["stability"]),
            "--survival",
            str(paths["survival"]),
            "--candidate-config",
            str(config_path),
            "--output",
            str(output_path),
            "--canonical-pattern-output",
            str(canonical_pattern_path),
            "--pattern-dominance-output",
            str(pattern_dominance_path),
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, (
        completed.stderr
    )

    canonical = pd.read_csv(
        canonical_pattern_path
    )

    assert canonical["pattern"].is_unique

    assert not canonical[
        "pattern"
    ].str.contains(
        "atr_regime=high",
        regex=False,
    ).any()

    assert canonical["pattern_size"].eq(
        1
    ).all()

    assert canonical["canonical_rank"].tolist() == list(
        range(
            1,
            len(canonical) + 1,
        )
    )

    dominance = pd.read_csv(
        pattern_dominance_path
    )

    if not dominance.empty:
        assert not dominance[
            "parent_pattern"
        ].str.contains(
            "atr_regime=high",
            regex=False,
            na=False,
        ).any()

        assert not dominance[
            "child_pattern"
        ].str.contains(
            "atr_regime=high",
            regex=False,
            na=False,
        ).any()


def test_runner_writes_robustness_ranking(
    tmp_path: Path,
) -> None:
    paths = _write_inputs(
        tmp_path
    )

    output_path = (
        tmp_path
        / "validated_edge_registry.csv"
    )

    robustness_ranking_path = (
        tmp_path
        / "validated_edge_robustness_ranking.csv"
    )

    completed = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--ranking",
            str(paths["ranking"]),
            "--validation",
            str(paths["validation"]),
            "--forward",
            str(paths["forward"]),
            "--stability",
            str(paths["stability"]),
            "--survival",
            str(paths["survival"]),
            "--output",
            str(output_path),
            "--robustness-ranking-output",
            str(robustness_ranking_path),
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, (
        completed.stderr
    )

    assert robustness_ranking_path.exists()

    result = pd.read_csv(
        robustness_ranking_path
    )

    assert result.columns.tolist() == [
        "robustness_rank",
        "edge_id",
        "candidate",
        "historical_consistency_score",
        "historical_return_score",
        "historical_profit_factor_score",
        "forward_return_score",
        "forward_profit_factor_score",
        "effect_size_score",
        "statistical_significance_score",
        "stability_score_normalized",
        "worst_fold_score",
        "survival_score",
        "composite_robustness_score",
    ]

    assert result["robustness_rank"].tolist() == list(
        range(
            1,
            len(result) + 1,
        )
    )

    assert result[
        "composite_robustness_score"
    ].is_monotonic_decreasing

    assert result["edge_id"].is_unique

    assert result["candidate"].is_unique
