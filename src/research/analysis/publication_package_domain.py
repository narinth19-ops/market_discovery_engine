from __future__ import annotations

from dataclasses import dataclass


def _require_nonempty(value: str, field_name: str) -> None:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{field_name} must not be empty")


def _require_sha256(value: str, field_name: str) -> None:
    _require_nonempty(value, field_name)
    digest = value.removeprefix("sha256:")
    if (
        not value.startswith("sha256:")
        or len(digest) != 64
        or any(character not in "0123456789abcdef" for character in digest)
    ):
        raise ValueError(
            f"{field_name} must use sha256:<64 lowercase hex>"
        )


def _require_positive_version(value: int, field_name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f"{field_name} must be a positive version")


@dataclass(frozen=True, order=True)
class PublicationArtifact:
    ordinal: int
    logical_name: str
    media_type: str
    byte_count: int
    sha256: str
    content: bytes

    def __post_init__(self) -> None:
        if (
            isinstance(self.ordinal, bool)
            or not isinstance(self.ordinal, int)
            or self.ordinal < 0
        ):
            raise ValueError("ordinal must be a non-negative integer")
        _require_nonempty(self.logical_name, "logical_name")
        _require_nonempty(self.media_type, "media_type")
        if not isinstance(self.content, bytes) or not self.content:
            raise ValueError("artifact content must not be empty")
        if (
            isinstance(self.byte_count, bool)
            or not isinstance(self.byte_count, int)
            or self.byte_count != len(self.content)
        ):
            raise ValueError("byte_count must equal content length")
        _require_sha256(self.sha256, "sha256")


@dataclass(frozen=True)
class PublicationManifest:
    publication_package_version: int
    serialized_publication_contract_version: int
    publication_schema_version: int
    publication_identity_contract_version: int
    manifest_identity_contract_version: int
    manifest_identity: str
    publication_aggregate_identity: str
    source_reconciled_registry_identity: str
    artifact_count: int
    artifacts: tuple[PublicationArtifact, ...]

    def __post_init__(self) -> None:
        for field_name in (
            "publication_package_version",
            "serialized_publication_contract_version",
            "publication_schema_version",
            "publication_identity_contract_version",
            "manifest_identity_contract_version",
        ):
            _require_positive_version(getattr(self, field_name), field_name)
        for field_name in (
            "manifest_identity",
            "publication_aggregate_identity",
            "source_reconciled_registry_identity",
        ):
            _require_sha256(getattr(self, field_name), field_name)
        if not isinstance(self.artifacts, tuple) or any(
            not isinstance(value, PublicationArtifact)
            for value in self.artifacts
        ):
            raise ValueError("artifacts must be an immutable tuple")
        if (
            isinstance(self.artifact_count, bool)
            or not isinstance(self.artifact_count, int)
            or self.artifact_count != len(self.artifacts)
        ):
            raise ValueError("artifact_count must equal inventory length")
        names = tuple(value.logical_name for value in self.artifacts)
        ordinals = tuple(value.ordinal for value in self.artifacts)
        if len(set(names)) != len(names):
            raise ValueError("duplicate artifact logical name")
        if len(set(ordinals)) != len(ordinals):
            raise ValueError("duplicate artifact ordinal")
        if ordinals != tuple(range(len(self.artifacts))):
            raise ValueError("artifact ordinals must be contiguous")


@dataclass(frozen=True)
class ImmutablePublicationPackage:
    artifacts: tuple[PublicationArtifact, ...]
    manifest: PublicationManifest
    manifest_json: bytes

    def __post_init__(self) -> None:
        if not isinstance(self.artifacts, tuple) or any(
            not isinstance(value, PublicationArtifact)
            for value in self.artifacts
        ):
            raise ValueError("artifacts must be an immutable tuple")
        if not isinstance(self.manifest, PublicationManifest):
            raise ValueError("manifest has invalid type")
        if self.artifacts != self.manifest.artifacts:
            raise ValueError("package and manifest inventory mismatch")
        if (
            not isinstance(self.manifest_json, bytes)
            or not self.manifest_json
        ):
            raise ValueError("manifest_json must not be empty")
