from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pandas as pd

from scripts import run_candidate_discovery as runner


class FakeCandidateSource:
    def get_candidates(self) -> list[SimpleNamespace]:
        return [
            SimpleNamespace(
                name="session=London__atr_regime=high",
                filters={},
            )
        ]


class FakeCandidateFilter:
    def apply(
        self,
        observations,
        filters,
        *,
        mask_index=None,
        prefix_mask_state=None,
    ):
        return observations


class FakeIncrementalWalkForward:
    def process_year(
        self,
        *,
        year: int,
        observations,
    ) -> None:
        pass

    def finalize(self) -> pd.DataFrame:
        return pd.DataFrame(
            {
                "test_year": [2024],
                "mean_r": [0.2],
                "profit_factor": [1.5],
                "count": [100],
            }
        )


class FakeFrameBuilder:
    def build(
        self,
        frame: pd.DataFrame,
    ) -> pd.DataFrame:
        return frame.copy()


class FakeCandidateRanker:
    def rank_frame(
        self,
        frame: pd.DataFrame,
        *,
        excluded_years=None,
    ) -> pd.DataFrame:
        return frame.copy()


def test_main_builds_and_exports_interaction_survival_report(
    monkeypatch,
    tmp_path: Path,
) -> None:
    final_summary_received: list[pd.DataFrame] = []
    exported_reports: list[tuple[pd.DataFrame, Path]] = []

    expected_report = pd.DataFrame(
        {
            "candidate": [
                "session=London__atr_regime=high",
            ],
            "robustness_score": [1.5],
        }
    )

    def fake_build_interaction_survival_report(
        observations: pd.DataFrame,
        *,
        report,
    ) -> pd.DataFrame:
        final_summary_received.append(observations.copy())
        return expected_report

    def fake_export_interaction_survival_report(
        report: pd.DataFrame,
        output_path: Path,
    ) -> None:
        exported_reports.append((report, output_path))

    survival_output_path = (
        tmp_path
        / "interaction_survival_report.csv"
    )

    monkeypatch.setattr(
        runner,
        "iter_observation_cache",
        lambda: iter(
            [
                (
                    2024,
                    pd.DataFrame(
                        {
                            "outcome_value": [0.2],
                        }
                    ),
                ),
            ]
        ),
    )
    monkeypatch.setattr(
        runner,
        "load_candidate_source",
        lambda: FakeCandidateSource(),
    )
    monkeypatch.setattr(
        runner,
        "CandidateFilter",
        FakeCandidateFilter,
    )
    monkeypatch.setattr(
        runner,
        "IncrementalWalkForward",
        FakeIncrementalWalkForward,
    )
    monkeypatch.setattr(
        runner,
        "CandidateRanker",
        FakeCandidateRanker,
    )
    monkeypatch.setattr(
        runner,
        "CandidateFeatureSummary",
        FakeFrameBuilder,
    )
    monkeypatch.setattr(
        runner,
        "FeatureImportanceReport",
        FakeFrameBuilder,
    )

    monkeypatch.setattr(
        runner,
        "OUTPUT_PATH",
        tmp_path / "discovery.csv",
    )
    monkeypatch.setattr(
        runner,
        "EXCLUSION_OUTPUT_PATH",
        tmp_path / "candidate_discovery_exclusions.csv",
    )
    monkeypatch.setattr(
        runner,
        "RANKING_OUTPUT_PATH",
        tmp_path / "ranking.csv",
    )
    monkeypatch.setattr(
        runner,
        "FEATURE_SUMMARY_OUTPUT_PATH",
        tmp_path / "feature_summary.csv",
    )
    monkeypatch.setattr(
        runner,
        "FEATURE_IMPORTANCE_OUTPUT_PATH",
        tmp_path / "feature_importance.csv",
    )
    monkeypatch.setattr(
        runner,
        "INTERACTION_SURVIVAL_OUTPUT_PATH",
        survival_output_path,
        raising=False,
    )

    monkeypatch.setattr(
        runner,
        "build_interaction_survival_report",
        fake_build_interaction_survival_report,
    )
    monkeypatch.setattr(
        runner,
        "export_interaction_survival_report",
        fake_export_interaction_survival_report,
    )

    runner.main()

    assert len(final_summary_received) == 1
    assert (
        final_summary_received[0].iloc[0]["candidate"]
        == "session=London__atr_regime=high"
    )

    assert len(exported_reports) == 1

    exported_report, exported_path = exported_reports[0]

    assert exported_report is expected_report
    assert exported_path == survival_output_path
