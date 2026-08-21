from __future__ import annotations

import hashlib
import os
import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence


def hash_file(
    path: Path,
    *,
    chunk_size: int = 1024 * 1024,
) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(
            lambda: source.read(chunk_size),
            b"",
        ):
            digest.update(chunk)
    return digest.hexdigest()


@dataclass(frozen=True)
class PublishedArtifact:
    name: str
    sha256: str
    byte_count: int


@dataclass(frozen=True)
class PublishedPackage:
    output_dir: Path
    artifacts: tuple[PublishedArtifact, ...]


class ImmutableResearchPublisher:
    def __init__(self, output_dir: Path) -> None:
        self.output_dir = Path(output_dir)
        if self.output_dir.exists():
            raise FileExistsError(
                "immutable output already exists: "
                f"{self.output_dir}"
            )

        self._staging_dir: Path | None = None
        self._verified: tuple[PublishedArtifact, ...] | None = None
        self._promoted = False

    def __enter__(self) -> Path:
        if self._staging_dir is not None:
            raise RuntimeError("publisher has already been entered")

        self.output_dir.parent.mkdir(
            parents=True,
            exist_ok=True,
        )
        self._staging_dir = Path(
            tempfile.mkdtemp(
                prefix=f".{self.output_dir.name}.",
                dir=self.output_dir.parent,
            )
        )
        return self._staging_dir

    def verify(
        self,
        artifact_names: Sequence[str],
    ) -> tuple[PublishedArtifact, ...]:
        staging_dir = self._require_staging()
        if self._promoted:
            raise RuntimeError("publisher has already promoted")
        if len(set(artifact_names)) != len(artifact_names):
            raise ValueError("artifact names must be unique")

        verified: list[PublishedArtifact] = []
        for name in artifact_names:
            artifact = self._artifact_path(
                staging_dir=staging_dir,
                name=name,
            )
            if not artifact.is_file():
                raise FileNotFoundError(
                    f"publication artifact is missing: {name}"
                )
            verified.append(
                PublishedArtifact(
                    name=name,
                    sha256=hash_file(artifact),
                    byte_count=artifact.stat().st_size,
                )
            )

        self._verified = tuple(verified)
        return self._verified

    def promote(self) -> PublishedPackage:
        staging_dir = self._require_staging()
        if self._verified is None:
            raise RuntimeError(
                "publication artifacts must be verified "
                "before promotion"
            )
        if self._promoted:
            raise RuntimeError("publisher has already promoted")
        if self.output_dir.exists():
            raise FileExistsError(
                "immutable output already exists: "
                f"{self.output_dir}"
            )

        verified_names = {
            record.name
            for record in self._verified
        }
        staged_names = {
            artifact.relative_to(staging_dir).as_posix()
            for artifact in staging_dir.rglob("*")
            if artifact.is_file()
        }
        unverified_names = staged_names - verified_names
        if unverified_names:
            raise ValueError(
                "publication artifact was not verified: "
                f"{min(unverified_names)}"
            )

        for record in self._verified:
            artifact = staging_dir / record.name
            if (
                not artifact.is_file()
                or hash_file(artifact) != record.sha256
            ):
                raise ValueError(
                    "publication artifact changed after "
                    f"verification: {record.name}"
                )

        os.replace(staging_dir, self.output_dir)
        self._promoted = True
        return PublishedPackage(
            output_dir=self.output_dir,
            artifacts=self._verified,
        )

    def __exit__(
        self,
        exc_type: object,
        exc: object,
        traceback: object,
    ) -> None:
        if not self._promoted and self._staging_dir is not None:
            shutil.rmtree(
                self._staging_dir,
                ignore_errors=True,
            )

    @staticmethod
    def _artifact_path(
        *,
        staging_dir: Path,
        name: str,
    ) -> Path:
        relative = Path(name)
        if (
            not name
            or relative.is_absolute()
            or any(part in {"", ".", ".."} for part in relative.parts)
        ):
            raise ValueError(
                "artifact name must be a safe relative file name"
            )
        return staging_dir / relative

    def _require_staging(self) -> Path:
        if self._staging_dir is None:
            raise RuntimeError("publisher has not been entered")
        return self._staging_dir
