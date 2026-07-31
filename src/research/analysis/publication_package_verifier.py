from __future__ import annotations

import csv
import io
from dataclasses import replace

from src.research.analysis.publication_identity import (
    PUBLICATION_AGGREGATE_IDENTITY_CONTRACT_VERSION,
    PUBLICATION_SCHEMA_VERSION,
)
from src.research.analysis.publication_package_contract import (
    ARTIFACT_SPECIFICATIONS,
    MANIFEST_KEYS,
    PROVENANCE_KEYS,
    PUBLICATION_PACKAGE_VERSION,
    PUBLICATION_ROOT_KEYS,
    SERIALIZED_PUBLICATION_CONTRACT_VERSION,
    SUMMARY_KEYS,
    canonical_json,
    manifest_document,
    parse_canonical_json,
)
from src.research.analysis.publication_package_domain import (
    ImmutablePublicationPackage,
    PublicationArtifact,
    PublicationManifest,
)
from src.research.analysis.publication_package_identity import (
    MANIFEST_IDENTITY_CONTRACT_VERSION,
    hash_bytes,
    verify_manifest_identity,
)


def _artifact_inventory(
    package: ImmutablePublicationPackage,
) -> dict[str, PublicationArtifact]:
    artifacts = package.artifacts
    if not isinstance(artifacts, tuple):
        raise ValueError("package artifacts must be a tuple")
    if len(artifacts) != len(ARTIFACT_SPECIFICATIONS):
        raise ValueError("missing or unexpected artifact")
    if any(not isinstance(value, PublicationArtifact) for value in artifacts):
        raise ValueError("unexpected artifact type")
    names = tuple(value.logical_name for value in artifacts)
    ordinals = tuple(value.ordinal for value in artifacts)
    if len(set(names)) != len(names):
        raise ValueError("duplicate artifact logical name")
    if len(set(ordinals)) != len(ordinals):
        raise ValueError("duplicate artifact ordinal")
    expected_names = tuple(
        value.logical_name for value in ARTIFACT_SPECIFICATIONS
    )
    expected_media = tuple(
        value.media_type for value in ARTIFACT_SPECIFICATIONS
    )
    if ordinals != tuple(range(len(ARTIFACT_SPECIFICATIONS))):
        raise ValueError("artifact ordinals are noncontiguous")
    if names != expected_names:
        raise ValueError("artifact order or filename mismatch")
    if tuple(value.media_type for value in artifacts) != expected_media:
        raise ValueError("artifact media type mismatch")
    for artifact in artifacts:
        if not isinstance(artifact.content, bytes):
            raise ValueError("artifact content must be bytes")
        if not artifact.content:
            raise ValueError("artifact content must not be empty")
        if artifact.byte_count != len(artifact.content):
            raise ValueError("artifact byte count mismatch")
        if artifact.sha256 != hash_bytes(artifact.content):
            raise ValueError("artifact hash mismatch")
    return dict(zip(names, artifacts, strict=True))


def _verify_versions(manifest: PublicationManifest) -> None:
    checks = (
        (
            manifest.publication_package_version,
            PUBLICATION_PACKAGE_VERSION,
            "package version",
        ),
        (
            manifest.serialized_publication_contract_version,
            SERIALIZED_PUBLICATION_CONTRACT_VERSION,
            "serialized-publication version",
        ),
        (
            manifest.publication_schema_version,
            PUBLICATION_SCHEMA_VERSION,
            "schema version",
        ),
        (
            manifest.publication_identity_contract_version,
            PUBLICATION_AGGREGATE_IDENTITY_CONTRACT_VERSION,
            "publication identity version",
        ),
        (
            manifest.manifest_identity_contract_version,
            MANIFEST_IDENTITY_CONTRACT_VERSION,
            "manifest identity version",
        ),
    )
    for observed, expected, name in checks:
        if observed != expected:
            raise ValueError(f"unsupported {name}")


def _verify_manifest(
    package: ImmutablePublicationPackage,
) -> None:
    manifest = package.manifest
    if not isinstance(manifest, PublicationManifest):
        raise ValueError("manifest has invalid type")
    if manifest.artifacts != package.artifacts:
        raise ValueError("package/manifest artifact inventory mismatch")
    if manifest.artifact_count != len(package.artifacts):
        raise ValueError("manifest artifact count mismatch")
    _verify_versions(manifest)
    verify_manifest_identity(manifest)
    document = parse_canonical_json(
        package.manifest_json,
        required_keys=MANIFEST_KEYS,
        document_name="manifest.json",
    )
    if document != manifest_document(manifest):
        raise ValueError("manifest JSON/object mismatch")


def _parse_csv(
    artifact: PublicationArtifact,
    expected_header: tuple[str, ...],
) -> tuple[dict[str, str], ...]:
    content = artifact.content
    if content.startswith(b"\xef\xbb\xbf"):
        raise ValueError(f"{artifact.logical_name} contains a BOM")
    if b"\r" in content:
        raise ValueError(f"{artifact.logical_name} must use LF endings")
    if not content.endswith(b"\n"):
        raise ValueError(f"{artifact.logical_name} requires final LF")
    try:
        text = content.decode("utf-8", errors="strict")
        parsed = list(
            csv.reader(
                io.StringIO(text, newline=""),
                delimiter=",",
                quotechar='"',
                doublequote=True,
                escapechar=None,
                strict=True,
            )
        )
    except (UnicodeDecodeError, csv.Error) as error:
        raise ValueError(f"malformed row in {artifact.logical_name}") from error
    if not parsed or tuple(parsed[0]) != expected_header:
        raise ValueError(f"incorrect header in {artifact.logical_name}")
    for row in parsed[1:]:
        if len(row) != len(expected_header):
            raise ValueError(f"malformed row in {artifact.logical_name}")
    output = io.StringIO(newline="")
    writer = csv.writer(
        output,
        delimiter=",",
        quotechar='"',
        quoting=csv.QUOTE_MINIMAL,
        doublequote=True,
        escapechar=None,
        lineterminator="\n",
    )
    writer.writerows(parsed)
    if output.getvalue().encode("utf-8") != content:
        raise ValueError(f"noncanonical CSV in {artifact.logical_name}")
    return tuple(
        dict(zip(expected_header, row, strict=True)) for row in parsed[1:]
    )


def _require_string_list(
    value: object,
    field_name: str,
) -> tuple[str, ...]:
    if not isinstance(value, list) or any(
        not isinstance(item, str) or not item for item in value
    ):
        raise ValueError(f"invalid {field_name}")
    result = tuple(value)
    if len(set(result)) != len(result):
        raise ValueError(f"duplicate serialized identity in {field_name}")
    return result


def _verify_metadata(
    artifacts: dict[str, PublicationArtifact],
    manifest: PublicationManifest,
) -> tuple[
    dict[str, object],
    dict[str, object],
    dict[str, object],
]:
    publication = parse_canonical_json(
        artifacts["publication.json"].content,
        required_keys=PUBLICATION_ROOT_KEYS,
        document_name="publication.json",
    )
    summary = parse_canonical_json(
        artifacts["summary.json"].content,
        required_keys=SUMMARY_KEYS,
        document_name="summary.json",
    )
    provenance = parse_canonical_json(
        artifacts["provenance.json"].content,
        required_keys=PROVENANCE_KEYS,
        document_name="provenance.json",
    )
    if (
        publication["publication_aggregate_identity"]
        != manifest.publication_aggregate_identity
    ):
        raise ValueError("publication identity mismatch")
    if (
        publication["source_reconciled_registry_identity"]
        != manifest.source_reconciled_registry_identity
    ):
        raise ValueError("source reconciled-registry identity mismatch")
    if (
        publication["publication_schema_version"]
        != manifest.publication_schema_version
    ):
        raise ValueError("publication schema mismatch")
    if (
        publication["identity_contract_version"]
        != manifest.publication_identity_contract_version
    ):
        raise ValueError("publication identity contract mismatch")
    if (
        summary["publication_summary_identity"]
        != publication["publication_summary_identity"]
    ):
        raise ValueError("summary identity mismatch")
    if (
        provenance["publication_provenance_identity"]
        != publication["publication_provenance_identity"]
    ):
        raise ValueError("provenance identity mismatch")
    if (
        summary["source_reconciled_registry_identity"]
        != manifest.source_reconciled_registry_identity
        or provenance["source_reconciled_registry_identity"]
        != manifest.source_reconciled_registry_identity
    ):
        raise ValueError("source commitment mismatch")
    if (
        provenance["publication_schema_version"]
        != manifest.publication_schema_version
    ):
        raise ValueError("schema commitment mismatch")
    return publication, summary, provenance


def _verify_csv_inventories(
    artifacts: dict[str, PublicationArtifact],
    publication: dict[str, object],
    summary: dict[str, object],
) -> dict[str, tuple[dict[str, str], ...]]:
    rows_by_name: dict[str, tuple[dict[str, str], ...]] = {}
    for specification in ARTIFACT_SPECIFICATIONS:
        if specification.csv_header is None:
            continue
        rows = _parse_csv(
            artifacts[specification.logical_name],
            specification.csv_header,
        )
        rows_by_name[specification.logical_name] = rows
        assert specification.summary_count_key is not None
        if summary[specification.summary_count_key] != len(rows):
            raise ValueError(
                f"{specification.logical_name} row count mismatch"
            )
        assert specification.identity_column is not None
        identities = tuple(
            row[specification.identity_column] for row in rows
        )
        if len(set(identities)) != len(identities):
            raise ValueError(
                f"duplicate serialized identity in "
                f"{specification.logical_name}"
            )
        assert specification.publication_inventory_key is not None
        expected = _require_string_list(
            publication[specification.publication_inventory_key],
            specification.publication_inventory_key,
        )
        if identities != expected:
            raise ValueError(
                f"{specification.logical_name} identity inventory mismatch"
            )
    return rows_by_name


def _verify_foreign_keys(
    rows: dict[str, tuple[dict[str, str], ...]],
) -> None:
    dispositions = {
        value["candidate_identity"] for value in rows["dispositions.csv"]
    }
    bindings = {
        value["evidence_binding_identity"]
        for value in rows["evidence_bindings.csv"]
    }
    references = {
        value["evidence_reference_identity"]
        for value in rows["evidence_references.csv"]
    }
    for value in rows["relationships.csv"]:
        if value["evidence_binding_identity"] not in bindings:
            raise ValueError("relationship references unknown evidence binding")
        if value["subject_candidate_identity"] not in dispositions:
            raise ValueError(
                "relationship subject references missing disposition"
            )
    for value in rows["evidence_binding_members.csv"]:
        if value["evidence_binding_identity"] not in bindings:
            raise ValueError("binding member references unknown binding")
        if value["evidence_reference_identity"] not in references:
            raise ValueError(
                "binding member references unknown evidence reference"
            )
    for value in rows["registry_members.csv"]:
        if value["candidate_identity"] not in dispositions:
            raise ValueError("member references missing disposition")


def verify_publication_package(
    package: ImmutablePublicationPackage,
) -> ImmutablePublicationPackage:
    if not isinstance(package, ImmutablePublicationPackage):
        raise ValueError("invalid publication package")
    artifacts = _artifact_inventory(package)
    _verify_manifest(package)
    publication, summary, _ = _verify_metadata(
        artifacts, package.manifest
    )
    rows = _verify_csv_inventories(
        artifacts, publication, summary
    )
    _verify_foreign_keys(rows)
    for artifact in package.artifacts:
        replace(artifact)
    replace(package.manifest)
    replace(package)
    return package
