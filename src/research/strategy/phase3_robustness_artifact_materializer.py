"""Immutable artifact materialization boundary for Phase-3 robustness results."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Phase3RobustnessArtifactMaterializer:
    artifacts: dict[str, bytes]

    def __init__(
        self,
        *,
        artifacts: dict[str, bytes],
    ) -> None:
        if not artifacts:
            raise ValueError(
                "phase3 robustness artifacts must not be empty"
            )

        for name, payload in artifacts.items():
            if (
                not isinstance(name, str)
                or not name
                or Path(name).is_absolute()
                or any(
                    part in {"", ".", ".."}
                    for part in Path(name).parts
                )
            ):
                raise ValueError(
                    "artifact name must be safe relative path"
                )

            if not isinstance(payload, bytes):
                raise TypeError(
                    "artifact payload must be bytes"
                )

        object.__setattr__(
            self,
            "artifacts",
            dict(artifacts),
        )

    def materialize(
        self,
        staging_dir: Path,
    ) -> tuple[str, ...]:
        written: list[str] = []

        for name, payload in self.artifacts.items():
            target = staging_dir / name
            target.write_bytes(payload)
            written.append(name)

        return tuple(written)
