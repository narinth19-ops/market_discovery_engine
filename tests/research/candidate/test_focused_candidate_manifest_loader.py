import pandas as pd
import pytest

from src.research.candidate.generator import Candidate
from src.research.candidate.focused_manifest import (
    FocusedCandidateManifestLoader,
)


def test_loader_builds_candidates_from_manifest(
    tmp_path,
) -> None:
    manifest_path = (
        tmp_path
        / "focused_depth_4_candidate_manifest.csv"
    )

    pd.DataFrame(
        {
            "candidate": [
                (
                    "atr_regime=high"
                    "__session=Asia"
                    "__weekday=Monday"
                ),
                (
                    "atr_regime=high"
                    "__session=London"
                    "__weekday=Tuesday"
                ),
            ],
            "source_zone_count": [
                2,
                1,
            ],
        }
    ).to_csv(
        manifest_path,
        index=False,
    )

    result = (
        FocusedCandidateManifestLoader()
        .load(
            manifest_path
        )
    )

    assert result == [
        Candidate(
            name=(
                "atr_regime=high"
                "__session=Asia"
                "__weekday=Monday"
            ),
            filters={
                "atr_regime": "high",
                "session": "Asia",
                "weekday": "Monday",
            },
        ),
        Candidate(
            name=(
                "atr_regime=high"
                "__session=London"
                "__weekday=Tuesday"
            ),
            filters={
                "atr_regime": "high",
                "session": "London",
                "weekday": "Tuesday",
            },
        ),
    ]


def test_loader_requires_candidate_column(
    tmp_path,
) -> None:
    manifest_path = (
        tmp_path
        / "focused_depth_4_candidate_manifest.csv"
    )

    pd.DataFrame(
        {
            "source_zone_count": [
                1,
            ],
        }
    ).to_csv(
        manifest_path,
        index=False,
    )

    with pytest.raises(
        ValueError,
        match="candidate",
    ):
        (
            FocusedCandidateManifestLoader()
            .load(
                manifest_path
            )
        )


def test_loader_rejects_duplicate_candidates(
    tmp_path,
) -> None:
    manifest_path = (
        tmp_path
        / "focused_depth_4_candidate_manifest.csv"
    )

    pd.DataFrame(
        {
            "candidate": [
                (
                    "session=Asia"
                    "__weekday=Monday"
                ),
                (
                    "weekday=Monday"
                    "__session=Asia"
                ),
            ],
        }
    ).to_csv(
        manifest_path,
        index=False,
    )

    with pytest.raises(
        ValueError,
        match="duplicate",
    ):
        (
            FocusedCandidateManifestLoader()
            .load(
                manifest_path
            )
        )


def test_loader_rejects_invalid_candidate(
    tmp_path,
) -> None:
    manifest_path = (
        tmp_path
        / "focused_depth_4_candidate_manifest.csv"
    )

    pd.DataFrame(
        {
            "candidate": [
                "session=Asia__invalid",
            ],
        }
    ).to_csv(
        manifest_path,
        index=False,
    )

    with pytest.raises(
        ValueError,
        match="Invalid candidate component",
    ):
        (
            FocusedCandidateManifestLoader()
            .load(
                manifest_path
            )
        )
