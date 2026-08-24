from __future__ import annotations

from dataclasses import dataclass
import re


_SHA256_RE = re.compile(
    r"^sha256:[0-9a-f]{64}$"
)


def _require_identity(value: str) -> str:
    if (
        not isinstance(value, str)
        or _SHA256_RE.fullmatch(value) is None
    ):
        raise ValueError(
            "identity must be sha256:<64 lowercase hex>"
        )
    return value


@dataclass(frozen=True)
class Phase3RobustnessExecutionRequest:
    result_identity: str
    artifact_identity: str

    def __post_init__(self) -> None:
        _require_identity(self.result_identity)
        _require_identity(self.artifact_identity)
