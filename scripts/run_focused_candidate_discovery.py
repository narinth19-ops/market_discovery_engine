import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from scripts.run_candidate_discovery import run_candidate_discovery
from src.research.candidate.defaults import (
    create_static_candidate_source,
)
from src.research.candidate.focused_manifest import (
    FocusedCandidateManifestLoader,
)


MANIFEST_PATH = Path(
    "results/focused_depth_4_candidate_manifest.csv"
)

OUTPUT_PATH = Path(
    "results/focused_candidate_discovery_walk_forward.csv"
)
SUMMARY_STREAM_PATH = Path(
    "results/.focused_candidate_discovery_summaries.csv"
)
TIMING_OUTPUT_PATH = Path(
    "results/focused_candidate_discovery_timing.csv"
)
RANKING_OUTPUT_PATH = Path(
    "results/focused_candidate_discovery_ranking.csv"
)
FORWARD_REPORT_OUTPUT_PATH = Path(
    "results/focused_candidate_discovery_forward_report.csv"
)
FEATURE_SUMMARY_OUTPUT_PATH = Path(
    "results/focused_candidate_feature_summary.csv"
)
FEATURE_IMPORTANCE_OUTPUT_PATH = Path(
    "results/focused_candidate_feature_importance.csv"
)
INTERACTION_SURVIVAL_OUTPUT_PATH = Path(
    "results/focused_interaction_survival_report.csv"
)
EXCLUSION_OUTPUT_PATH = Path(
    "results/focused_candidate_discovery_exclusions.csv"
)


def main() -> None:
    candidates = FocusedCandidateManifestLoader().load(
        MANIFEST_PATH
    )
    candidate_source = create_static_candidate_source(
        candidates
    )

    run_candidate_discovery(
        candidate_source=candidate_source,
        output_path=OUTPUT_PATH,
        summary_stream_path=SUMMARY_STREAM_PATH,
        timing_output_path=TIMING_OUTPUT_PATH,
        ranking_output_path=RANKING_OUTPUT_PATH,
        forward_report_output_path=FORWARD_REPORT_OUTPUT_PATH,
        feature_summary_output_path=FEATURE_SUMMARY_OUTPUT_PATH,
        feature_importance_output_path=(
            FEATURE_IMPORTANCE_OUTPUT_PATH
        ),
        interaction_survival_output_path=(
            INTERACTION_SURVIVAL_OUTPUT_PATH
        ),
        exclusion_output_path=EXCLUSION_OUTPUT_PATH,
    )


if __name__ == "__main__":
    main()
