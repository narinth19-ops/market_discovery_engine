from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re


_SHA256_RE = re.compile(r"^sha256:[0-9a-f]{64}$")


def _require_sha256(value: str) -> str:
    if (
        not isinstance(value, str)
        or _SHA256_RE.fullmatch(value) is None
    ):
        raise ValueError("artifact identity must be sha256:<64 lowercase hex>")
    return value


@dataclass(frozen=True)
class Phase3RobustnessArtifactIdentity:
    artifact_identity: str

    def __post_init__(self) -> None:
        _require_sha256(self.artifact_identity)


def compute_phase3_robustness_artifact_identity(
    artifacts: tuple[tuple[str, bytes], ...],
) -> Phase3RobustnessArtifactIdentity:
    if not artifacts:
        raise ValueError(
            "artifact inventory must not be empty"
        )

    canonical: list[dict[str, object]] = []

    for name, payload in sorted(artifacts, key=lambda item: item[0]):
        if (
            not isinstance(name, str)
            or not name
            or name.startswith("/")
            or any(part in {"", ".", ".."} for part in name.split("/"))
        ):
            raise ValueError(
                "artifact name must be safe relative path"
            )

        if not isinstance(payload, bytes):
            raise TypeError(
                "artifact payload must be bytes"
            )

        canonical.append(
            {
                "name": name,
                "payload_sha256": hashlib.sha256(payload).hexdigest(),
            }
        )

    encoded = json.dumps(
        canonical,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

    identity = (
        "sha256:"
        + hashlib.sha256(encoded).hexdigest()
    )

    return identity
