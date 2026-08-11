"""Immutable package-tree runtime values for A7 execution."""

from __future__ import annotations

from dataclasses import dataclass

from src.research.temporal_stability.runtime_observations import (
    PackageTreeEntry,
)


__all__ = ("PackageTreeValue",)


@dataclass(frozen=True)
class PackageTreeValue:
    entries: tuple[PackageTreeEntry, ...]

    def __post_init__(self) -> None:
        if type(self.entries) is not tuple:
            raise TypeError("entries must be an exact tuple")
        if any(
            type(entry) is not PackageTreeEntry
            for entry in self.entries
        ):
            raise TypeError(
                "entries must contain exact PackageTreeEntry values"
            )

        paths = tuple(
            entry.relative_path
            for entry in self.entries
        )
        if len(set(paths)) != len(paths):
            raise ValueError(
                "package-tree relative paths must be unique"
            )
