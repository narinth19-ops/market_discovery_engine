from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.research.candidate.candidate_uniqueness_validator import (
    CandidateUniquenessValidator,
)
from src.research.candidate.generator import Candidate
from src.research.candidate.parser import CandidateParser


class FocusedCandidateManifestLoader:
    def __init__(
        self,
        parser: CandidateParser | None = None,
        uniqueness_validator: CandidateUniquenessValidator | None = None,
    ) -> None:
        self.parser = parser or CandidateParser()
        self.uniqueness_validator = (
            uniqueness_validator
            or CandidateUniquenessValidator()
        )

    def load(
        self,
        path: str | Path,
    ) -> list[Candidate]:
        manifest_path = Path(path)

        manifest = pd.read_csv(
            manifest_path
        )

        if "candidate" not in manifest.columns:
            raise ValueError(
                "Focused candidate manifest requires "
                "'candidate' column"
            )

        candidates = [
            self._build_candidate(
                candidate_name
            )
            for candidate_name in manifest[
                "candidate"
            ].tolist()
        ]

        uniqueness_report = (
            self.uniqueness_validator.validate(
                candidates
            )
        )

        if (
            uniqueness_report
            .duplicate_candidates
            > 0
        ):
            raise ValueError(
                "Focused candidate manifest contains "
                f"{uniqueness_report.duplicate_candidates} "
                "duplicate candidate(s)"
            )

        return candidates

    def _build_candidate(
        self,
        candidate_name: object,
    ) -> Candidate:
        if not isinstance(
            candidate_name,
            str,
        ):
            raise ValueError(
                "Candidate name must be a string"
            )

        filters = self.parser.parse(
            candidate_name
        )

        return Candidate(
            name=candidate_name,
            filters=filters,
        )
