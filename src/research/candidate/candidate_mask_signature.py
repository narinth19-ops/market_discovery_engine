from __future__ import annotations

from dataclasses import dataclass
from hashlib import blake2b

import pandas as pd


@dataclass(frozen=True)
class CandidateMaskSignature:
    observation_count: int
    matched_count: int
    digest: str


class CandidateMaskSignatureBuilder:
    def __init__(self) -> None:
        self._observation_count = 0
        self._matched_count = 0
        self._hasher = blake2b(digest_size=32)

    def update(
        self,
        *,
        year: int,
        mask: pd.Series,
    ) -> None:
        if not pd.api.types.is_bool_dtype(mask.dtype):
            raise TypeError(
                "Candidate mask must use a boolean dtype"
            )

        values = mask.to_numpy(
            dtype=bool,
            copy=False,
        )

        observation_count = len(values)
        matched_count = int(values.sum())

        self._observation_count += observation_count
        self._matched_count += matched_count

        self._hasher.update(
            b"year:"
        )
        self._hasher.update(
            str(year).encode("utf-8")
        )
        self._hasher.update(
            b";length:"
        )
        self._hasher.update(
            str(observation_count).encode("utf-8")
        )
        self._hasher.update(
            b";mask:"
        )
        self._hasher.update(
            values.tobytes()
        )
        self._hasher.update(
            b";"
        )

    def finalize(
        self,
    ) -> CandidateMaskSignature:
        return CandidateMaskSignature(
            observation_count=self._observation_count,
            matched_count=self._matched_count,
            digest=self._hasher.copy().hexdigest(),
        )
