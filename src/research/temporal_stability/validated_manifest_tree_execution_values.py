"""Immutable validated-manifest-tree values for A7 execution."""

from __future__ import annotations

from dataclasses import dataclass
import re

from src.research.temporal_stability.source_contract_domain import (
    FutureManifestContractAuthority,
)


__all__ = (
    "ManifestTreeEntryValue",
    "ValidatedManifestTreeValue",
)


_RAW_SHA256 = re.compile(r"[0-9a-f]{64}")
_PREFIXED_SHA256 = re.compile(r"sha256:[0-9a-f]{64}")


def _validate_relative_path(value: object) -> None:
    if type(value) is not str:
        raise TypeError("relative_path must be an exact string")
    if not value:
        raise ValueError("relative_path must be nonempty")
    if value.startswith("/") or "\\" in value:
        raise ValueError("relative_path must use canonical relative syntax")

    components = value.split("/")
    if any(
        component in {"", ".", ".."}
        for component in components
    ):
        raise ValueError(
            "relative_path contains a prohibited path component"
        )

    try:
        value.encode("utf-8", errors="strict")
    except UnicodeEncodeError as error:
        raise ValueError(
            "relative_path must be valid UTF-8"
        ) from error


@dataclass(frozen=True)
class ManifestTreeEntryValue:
    relative_path: str
    byte_count: int
    sha256: str

    def __post_init__(self) -> None:
        _validate_relative_path(self.relative_path)

        if type(self.byte_count) is not int or self.byte_count < 0:
            raise ValueError(
                "byte_count must be an exact nonnegative integer"
            )

        if (
            type(self.sha256) is not str
            or _RAW_SHA256.fullmatch(self.sha256) is None
        ):
            raise ValueError(
                "sha256 must be an exact raw lowercase SHA-256"
            )


@dataclass(frozen=True)
class ValidatedManifestTreeValue:
    authority: FutureManifestContractAuthority
    scientific_run_identity: str
    entries: tuple[ManifestTreeEntryValue, ...]

    def __post_init__(self) -> None:
        if type(self.authority) is not FutureManifestContractAuthority:
            raise TypeError(
                "authority must be an exact "
                "FutureManifestContractAuthority"
            )

        if type(self.scientific_run_identity) is not str:
            raise TypeError(
                "scientific_run_identity must be an exact string"
            )
        if (
            _PREFIXED_SHA256.fullmatch(
                self.scientific_run_identity
            )
            is None
        ):
            raise ValueError(
                "scientific_run_identity must be a prefixed "
                "lowercase SHA-256"
            )

        if type(self.entries) is not tuple:
            raise TypeError("entries must be an exact tuple")
        if any(
            type(entry) is not ManifestTreeEntryValue
            for entry in self.entries
        ):
            raise TypeError(
                "entries must contain exact ManifestTreeEntryValue values"
            )

        observed_paths = tuple(
            entry.relative_path
            for entry in self.entries
        )
        expected_paths = self.authority.ordered_artifacts

        if len(self.entries) != len(expected_paths):
            raise ValueError(
                "manifest entry cardinality does not match authority"
            )
        if observed_paths != expected_paths:
            raise ValueError(
                "manifest entry order does not match authority"
            )
        if len(set(observed_paths)) != len(observed_paths):
            raise ValueError("manifest entry paths must be unique")
        if (
            self.authority.manifest_self_excluded
            and self.authority.manifest_path in observed_paths
        ):
            raise ValueError(
                "manifest entry inventory must exclude manifest itself"
            )

    @property
    def manifest_contract_identity(self) -> str:
        return self.authority.contract_identity
