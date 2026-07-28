from __future__ import annotations

import hashlib
import json
import struct
from dataclasses import dataclass
from typing import Mapping

import numpy as np
import pandas as pd

from src.research.candidate.canonical import (
    canonical_candidate_name,
)
from src.research.candidate.parser import CandidateParser


MASK_ENCODING_VERSION = 1
REQUIRED_IDENTITY_FIELDS = frozenset(
    {
        "year",
        "partition_sha256",
        "partition_row_count",
        "observation_identity",
        "observation_order_sha256",
        "index_identity",
        "candidate",
        "fold_identity",
    }
)


@dataclass(frozen=True)
class CanonicalObservationMask:
    sha256: str
    evidence_identity_sha256: str
    selected_count: int
    mask_length: int
    masks_semantically_valid: bool
    encoding_version: int = MASK_ENCODING_VERSION


class CanonicalObservationMaskEncoder:
    def encode(
        self,
        *,
        mask: pd.Series,
        identity: Mapping[str, object],
    ) -> CanonicalObservationMask:
        normalized_identity = self._validate_identity(
            identity
        )
        values = self._validate_mask(
            mask=mask,
            expected_length=normalized_identity[
                "partition_row_count"
            ],
        )
        content_metadata = {
            "encoding_version": MASK_ENCODING_VERSION,
            "year": normalized_identity["year"],
            "partition_sha256": normalized_identity[
                "partition_sha256"
            ],
            "partition_row_count": normalized_identity[
                "partition_row_count"
            ],
            "observation_identity": normalized_identity[
                "observation_identity"
            ],
            "observation_order_sha256": normalized_identity[
                "observation_order_sha256"
            ],
            "index_identity": normalized_identity[
                "index_identity"
            ],
            "mask_length": len(values),
        }
        content_bytes = self._canonical_json(
            content_metadata
        )
        payload = (
            b"MDE-MASK\0"
            + struct.pack(">Q", len(content_bytes))
            + content_bytes
            + struct.pack(">Q", len(values))
            + values.tobytes(order="C")
        )
        mask_sha256 = self._sha256(payload)
        evidence_identity = {
            **content_metadata,
            "candidate": normalized_identity[
                "candidate"
            ],
            "fold_identity": normalized_identity[
                "fold_identity"
            ],
            "mask_sha256": mask_sha256,
        }
        return CanonicalObservationMask(
            sha256=mask_sha256,
            evidence_identity_sha256=self._sha256(
                self._canonical_json(
                    evidence_identity
                )
            ),
            selected_count=int(values.sum()),
            mask_length=len(values),
            masks_semantically_valid=True,
        )

    @staticmethod
    def _canonical_json(
        value: Mapping[str, object],
    ) -> bytes:
        return json.dumps(
            value,
            allow_nan=False,
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")

    @staticmethod
    def _sha256(value: bytes) -> str:
        return f"sha256:{hashlib.sha256(value).hexdigest()}"

    @staticmethod
    def _validate_mask(
        *,
        mask: pd.Series,
        expected_length: int,
    ) -> np.ndarray:
        if not isinstance(mask, pd.Series):
            raise TypeError("mask must be a pandas Series")
        if mask.ndim != 1:
            raise ValueError("mask must be one-dimensional")
        if mask.dtype != bool:
            raise TypeError(
                "mask must have non-nullable boolean dtype"
            )
        if mask.isna().any():
            raise ValueError("mask must not contain nulls")
        if len(mask) != expected_length:
            raise ValueError(
                "mask length must equal partition row count"
            )
        if len(mask.index) != expected_length:
            raise ValueError(
                "index length must equal partition row count"
            )
        return np.ascontiguousarray(
            mask.to_numpy(dtype=np.bool_, copy=True),
            dtype=np.uint8,
        )

    @staticmethod
    def _validate_identity(
        identity: Mapping[str, object],
    ) -> dict[str, object]:
        missing = REQUIRED_IDENTITY_FIELDS - set(
            identity
        )
        if missing:
            raise ValueError(
                "mask identity is missing fields: "
                f"{sorted(missing)}"
            )
        year = identity["year"]
        row_count = identity["partition_row_count"]
        if not isinstance(year, int):
            raise TypeError("year must be an integer")
        if not isinstance(row_count, int) or row_count < 0:
            raise ValueError(
                "partition_row_count must be non-negative"
            )
        partition_sha256 = identity[
            "partition_sha256"
        ]
        order_sha256 = identity[
            "observation_order_sha256"
        ]
        for name, digest in (
            ("partition_sha256", partition_sha256),
            ("observation_order_sha256", order_sha256),
        ):
            if (
                not isinstance(digest, str)
                or len(digest.removeprefix("sha256:")) != 64
            ):
                raise ValueError(
                    f"{name} must contain a SHA-256 digest"
                )
        candidate = identity["candidate"]
        if not isinstance(candidate, str):
            raise TypeError("candidate must be a string")
        parsed = CandidateParser().parse(candidate)
        if canonical_candidate_name(parsed) != candidate:
            raise ValueError(
                "candidate must use canonical identity ordering"
            )
        for name in (
            "observation_identity",
            "index_identity",
            "fold_identity",
        ):
            if not isinstance(identity[name], str) or not identity[
                name
            ]:
                raise ValueError(f"{name} must be non-empty")
        return {
            name: identity[name]
            for name in REQUIRED_IDENTITY_FIELDS
        }
