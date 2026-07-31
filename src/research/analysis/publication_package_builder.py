from __future__ import annotations

import json
from dataclasses import replace

from src.research.analysis.publication_identity import (
    PUBLICATION_AGGREGATE_IDENTITY_CONTRACT_VERSION,
    PUBLICATION_SCHEMA_VERSION,
)
from src.research.analysis.publication_package_domain import (
    ImmutablePublicationPackage,
    PublicationArtifact,
    PublicationManifest,
)
from src.research.analysis.publication_package_identity import (
    MANIFEST_IDENTITY_CONTRACT_VERSION,
    compute_manifest_identity,
    hash_bytes,
    verify_manifest_identity,
)
from src.research.analysis.publication_serializer import (
    SerializedPublication,
)


PUBLICATION_PACKAGE_VERSION = 1
SERIALIZED_PUBLICATION_CONTRACT_VERSION = 1

_ARTIFACT_SPECS = (
    (
        "registry_members.csv",
        "registry_members_csv",
        "text/csv; charset=utf-8",
    ),
    (
        "dispositions.csv",
        "dispositions_csv",
        "text/csv; charset=utf-8",
    ),
    (
        "relationships.csv",
        "relationships_csv",
        "text/csv; charset=utf-8",
    ),
    (
        "evidence_references.csv",
        "evidence_references_csv",
        "text/csv; charset=utf-8",
    ),
    (
        "evidence_bindings.csv",
        "evidence_bindings_csv",
        "text/csv; charset=utf-8",
    ),
    (
        "evidence_binding_members.csv",
        "evidence_binding_members_csv",
        "text/csv; charset=utf-8",
    ),
    (
        "summary.json",
        "summary_json",
        "application/json; charset=utf-8",
    ),
    (
        "provenance.json",
        "provenance_json",
        "application/json; charset=utf-8",
    ),
    (
        "publication.json",
        "publication_json",
        "application/json; charset=utf-8",
    ),
)

_PUBLICATION_KEYS = frozenset(
    {
        "publication_aggregate_identity",
        "source_reconciled_registry_identity",
        "publication_schema_version",
        "identity_contract_version",
        "member_identities",
        "disposition_identities",
        "relationship_identities",
        "evidence_reference_identities",
        "evidence_binding_identities",
        "binding_member_identities",
        "publication_summary_identity",
        "publication_provenance_identity",
    }
)


def _canonical_json(value: object) -> bytes:
    return (
        json.dumps(
            value,
            allow_nan=False,
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        )
        + "\n"
    ).encode("utf-8")


def _reject_constant(value: str) -> None:
    raise ValueError(f"invalid JSON constant: {value}")


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    value: dict[str, object] = {}
    for key, item in pairs:
        if key in value:
            raise ValueError(f"duplicate JSON key: {key}")
        value[key] = item
    return value


def _publication_metadata(content: bytes) -> dict[str, object]:
    if not isinstance(content, bytes) or not content:
        raise ValueError("publication.json must not be empty")
    if content.startswith(b"\xef\xbb\xbf"):
        raise ValueError("publication.json must not contain a BOM")
    try:
        text = content.decode("utf-8", errors="strict")
        value = json.loads(
            text,
            object_pairs_hook=_unique_object,
            parse_constant=_reject_constant,
        )
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError("malformed publication.json") from error
    if not isinstance(value, dict) or frozenset(value) != _PUBLICATION_KEYS:
        raise ValueError("publication.json has unexpected schema")
    if _canonical_json(value) != content:
        raise ValueError("publication.json is not canonical")
    for field_name in (
        "publication_aggregate_identity",
        "source_reconciled_registry_identity",
    ):
        field_value = value[field_name]
        if not isinstance(field_value, str):
            raise ValueError(f"invalid {field_name}")
    for field_name in (
        "publication_schema_version",
        "identity_contract_version",
    ):
        field_value = value[field_name]
        if isinstance(field_value, bool) or not isinstance(field_value, int):
            raise ValueError(f"invalid {field_name}")
    if (
        value["publication_schema_version"] != PUBLICATION_SCHEMA_VERSION
        or value["identity_contract_version"]
        != PUBLICATION_AGGREGATE_IDENTITY_CONTRACT_VERSION
    ):
        raise ValueError("unsupported publication version")
    return value


def _manifest_document(
    manifest: PublicationManifest,
) -> dict[str, object]:
    return {
        "publication_package_version": (
            manifest.publication_package_version
        ),
        "serialized_publication_contract_version": (
            manifest.serialized_publication_contract_version
        ),
        "publication_schema_version": (
            manifest.publication_schema_version
        ),
        "publication_identity_contract_version": (
            manifest.publication_identity_contract_version
        ),
        "manifest_identity_contract_version": (
            manifest.manifest_identity_contract_version
        ),
        "manifest_identity": manifest.manifest_identity,
        "publication_aggregate_identity": (
            manifest.publication_aggregate_identity
        ),
        "source_reconciled_registry_identity": (
            manifest.source_reconciled_registry_identity
        ),
        "artifact_count": manifest.artifact_count,
        "artifacts": [
            {
                "ordinal": value.ordinal,
                "logical_name": value.logical_name,
                "media_type": value.media_type,
                "byte_count": value.byte_count,
                "sha256": value.sha256,
            }
            for value in manifest.artifacts
        ],
    }


class PublicationPackageBuilder:
    def build(
        self, serialized: SerializedPublication
    ) -> ImmutablePublicationPackage:
        if not isinstance(serialized, SerializedPublication):
            raise ValueError(
                "PublicationPackageBuilder requires SerializedPublication"
            )
        metadata = _publication_metadata(serialized.publication_json)
        artifacts = tuple(
            PublicationArtifact(
                ordinal=ordinal,
                logical_name=logical_name,
                media_type=media_type,
                byte_count=len(content),
                sha256=hash_bytes(content),
                content=content,
            )
            for ordinal, (
                logical_name,
                field_name,
                media_type,
            ) in enumerate(_ARTIFACT_SPECS)
            for content in (getattr(serialized, field_name),)
        )
        manifest_values = {
            "publication_package_version": PUBLICATION_PACKAGE_VERSION,
            "serialized_publication_contract_version": (
                SERIALIZED_PUBLICATION_CONTRACT_VERSION
            ),
            "publication_schema_version": metadata[
                "publication_schema_version"
            ],
            "publication_identity_contract_version": metadata[
                "identity_contract_version"
            ],
            "manifest_identity_contract_version": (
                MANIFEST_IDENTITY_CONTRACT_VERSION
            ),
            "publication_aggregate_identity": metadata[
                "publication_aggregate_identity"
            ],
            "source_reconciled_registry_identity": metadata[
                "source_reconciled_registry_identity"
            ],
            "artifact_count": len(artifacts),
            "artifacts": artifacts,
        }
        manifest = PublicationManifest(
            manifest_identity=compute_manifest_identity(**manifest_values),
            **manifest_values,
        )
        package = ImmutablePublicationPackage(
            artifacts=artifacts,
            manifest=manifest,
            manifest_json=_canonical_json(_manifest_document(manifest)),
        )
        return verify_immutable_publication_package(package)


def verify_immutable_publication_package(
    package: ImmutablePublicationPackage,
) -> ImmutablePublicationPackage:
    if not isinstance(package, ImmutablePublicationPackage):
        raise ValueError("invalid immutable publication package")
    if len(package.artifacts) != len(_ARTIFACT_SPECS):
        raise ValueError("missing or unexpected artifact")
    names = tuple(value.logical_name for value in package.artifacts)
    ordinals = tuple(value.ordinal for value in package.artifacts)
    if len(set(names)) != len(names) or len(set(ordinals)) != len(
        ordinals
    ):
        raise ValueError("duplicate artifact")
    expected_names = tuple(value[0] for value in _ARTIFACT_SPECS)
    expected_media = tuple(value[2] for value in _ARTIFACT_SPECS)
    if names != expected_names or ordinals != tuple(range(9)):
        raise ValueError("artifact inventory mismatch")
    if tuple(value.media_type for value in package.artifacts) != (
        expected_media
    ):
        raise ValueError("artifact media type mismatch")
    for artifact in package.artifacts:
        if artifact.byte_count != len(artifact.content):
            raise ValueError("artifact byte count mismatch")
        if artifact.sha256 != hash_bytes(artifact.content):
            raise ValueError("artifact hash mismatch")
        replace(artifact)
    manifest = package.manifest
    if manifest.artifacts != package.artifacts:
        raise ValueError("manifest artifact inventory mismatch")
    if (
        manifest.publication_package_version
        != PUBLICATION_PACKAGE_VERSION
        or manifest.serialized_publication_contract_version
        != SERIALIZED_PUBLICATION_CONTRACT_VERSION
        or manifest.publication_schema_version
        != PUBLICATION_SCHEMA_VERSION
        or manifest.publication_identity_contract_version
        != PUBLICATION_AGGREGATE_IDENTITY_CONTRACT_VERSION
    ):
        raise ValueError("unsupported package version")
    replace(manifest)
    verify_manifest_identity(manifest)
    expected_json = _canonical_json(_manifest_document(manifest))
    if package.manifest_json != expected_json:
        raise ValueError("manifest bytes mismatch")
    replace(package)
    return package
