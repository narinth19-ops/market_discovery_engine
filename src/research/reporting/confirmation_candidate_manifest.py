from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re


__all__ = (
    "ConfirmationCandidateManifest",
)


_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")


def _canonical_bytes(value: object) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _manifest_identity(
    candidates: tuple[str, ...],
) -> str:
    payload = {
        "contract_version": 1,
        "candidates": sorted(
            candidates,
            key=lambda value: value.encode("utf-8"),
        ),
    }

    return (
        "sha256:"
        + hashlib.sha256(
            _canonical_bytes(payload)
        ).hexdigest()
    )


@dataclass(frozen=True)
class ConfirmationCandidateManifest:

    candidates: tuple[str, ...]
    manifest_identity: str

    def __init__(
        self,
        *,
        candidates: tuple[str, ...],
    ) -> None:
        if type(candidates) is not tuple:
            raise TypeError(
                "candidates must be an exact tuple"
            )

        for candidate in candidates:
            if (
                type(candidate) is not str
                or _IDENTITY.fullmatch(candidate) is None
            ):
                raise ValueError(
                    "candidate identity must be sha256:<64 lowercase hex>"
                )

        if len(set(candidates)) != len(candidates):
            raise ValueError(
                "duplicate candidate identity"
            )

        object.__setattr__(
            self,
            "candidates",
            candidates,
        )

        object.__setattr__(
            self,
            "manifest_identity",
            _manifest_identity(candidates),
        )

    @property
    def count(self) -> int:
        return len(self.candidates)
