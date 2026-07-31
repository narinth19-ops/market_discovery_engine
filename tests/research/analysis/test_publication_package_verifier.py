from __future__ import annotations

import csv
import io
import json
import sys
from dataclasses import replace

import pytest

from src.research.analysis.publication_package_builder import (
    PublicationPackageBuilder,
)
from src.research.analysis.publication_package_contract import (
    ARTIFACT_SPECIFICATIONS,
    canonical_json,
    manifest_document,
)
from src.research.analysis.publication_package_domain import (
    ImmutablePublicationPackage,
    PublicationArtifact,
)
from src.research.analysis.publication_package_identity import (
    compute_manifest_identity,
    hash_bytes,
)
from src.research.analysis.publication_package_verifier import (
    verify_publication_package,
)
from tests.research.analysis.test_publication_package_builder import (
    _serialized,
)


def _package() -> ImmutablePublicationPackage:
    return PublicationPackageBuilder().build(_serialized())


def _manifest_identity(manifest) -> str:
    return compute_manifest_identity(
        publication_package_version=manifest.publication_package_version,
        serialized_publication_contract_version=(
            manifest.serialized_publication_contract_version
        ),
        publication_schema_version=manifest.publication_schema_version,
        publication_identity_contract_version=(
            manifest.publication_identity_contract_version
        ),
        manifest_identity_contract_version=(
            manifest.manifest_identity_contract_version
        ),
        publication_aggregate_identity=(
            manifest.publication_aggregate_identity
        ),
        source_reconciled_registry_identity=(
            manifest.source_reconciled_registry_identity
        ),
        artifact_count=manifest.artifact_count,
        artifacts=manifest.artifacts,
    )


def _with_artifact(
    package: ImmutablePublicationPackage,
    name: str,
    content: object,
) -> ImmutablePublicationPackage:
    artifacts = tuple(
        replace(
            artifact,
            content=content,
            byte_count=len(content) if isinstance(content, bytes) else 1,
            sha256=hash_bytes(content) if isinstance(content, bytes) else artifact.sha256,
        )
        if artifact.logical_name == name
        else artifact
        for artifact in package.artifacts
    )
    manifest = replace(
        package.manifest,
        artifacts=artifacts,
        manifest_identity=package.manifest.manifest_identity,
    )
    manifest = replace(
        manifest,
        manifest_identity=_manifest_identity(manifest),
    )
    return ImmutablePublicationPackage(
        artifacts=artifacts,
        manifest=manifest,
        manifest_json=canonical_json(manifest_document(manifest)),
    )


def _json_change(package, name, transform):
    artifact = next(
        value for value in package.artifacts if value.logical_name == name
    )
    document = json.loads(artifact.content)
    transform(document)
    return _with_artifact(package, name, canonical_json(document))


def _csv_change(package, name, transform):
    artifact = next(
        value for value in package.artifacts if value.logical_name == name
    )
    rows = list(csv.reader(io.StringIO(artifact.content.decode("utf-8"))))
    transform(rows)
    output = io.StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerows(rows)
    return _with_artifact(package, name, output.getvalue().encode("utf-8"))


def test_valid_package_returns_same_instance_repeatedly_without_mutation() -> None:
    package = _package()
    before = repr(package)
    assert verify_publication_package(package) is package
    assert verify_publication_package(package) is package
    assert repr(package) == before


def test_verifier_has_no_builder_or_serializer_dependency() -> None:
    module = sys.modules[
        "src.research.analysis.publication_package_verifier"
    ]
    names = frozenset(module.__dict__)
    assert "PublicationPackageBuilder" not in names
    assert "SerializedPublication" not in names


def test_invalid_type_and_defensively_invalid_domain_are_rejected() -> None:
    with pytest.raises(ValueError, match="package"):
        verify_publication_package(object())  # type: ignore[arg-type]

    package = _package()
    object.__setattr__(package.artifacts[0], "byte_count", 0)
    with pytest.raises(ValueError, match="byte count"):
        verify_publication_package(package)


@pytest.mark.parametrize(
    ("field", "message"),
    (
        ("publication_package_version", "package version"),
        (
            "serialized_publication_contract_version",
            "serialized-publication version",
        ),
        ("publication_schema_version", "schema version"),
        (
            "publication_identity_contract_version",
            "publication identity version",
        ),
        (
            "manifest_identity_contract_version",
            "manifest identity version",
        ),
    ),
)
def test_unsupported_versions_are_rejected(
    field: str, message: str
) -> None:
    package = _package()
    object.__setattr__(package.manifest, field, 999)
    with pytest.raises(ValueError, match=message):
        verify_publication_package(package)


@pytest.mark.parametrize(
    "mutation",
    (
        "missing",
        "unexpected",
        "duplicate_name",
        "duplicate_ordinal",
        "noncontiguous",
        "order",
        "filename",
        "media",
    ),
)
def test_artifact_inventory_contract_is_fail_closed(mutation: str) -> None:
    package = _package()
    artifacts = list(package.artifacts)
    if mutation == "missing":
        artifacts.pop()
    elif mutation == "unexpected":
        artifacts.append(replace(artifacts[-1], ordinal=9, logical_name="x"))
    elif mutation == "duplicate_name":
        artifacts[1] = replace(
            artifacts[1], logical_name=artifacts[0].logical_name
        )
    elif mutation == "duplicate_ordinal":
        artifacts[1] = replace(artifacts[1], ordinal=0)
    elif mutation == "noncontiguous":
        artifacts[1] = replace(artifacts[1], ordinal=9)
    elif mutation == "order":
        artifacts[0], artifacts[1] = artifacts[1], artifacts[0]
    elif mutation == "filename":
        artifacts[0] = replace(artifacts[0], logical_name="wrong.csv")
    elif mutation == "media":
        artifacts[0] = replace(artifacts[0], media_type="text/plain")
    object.__setattr__(package, "artifacts", tuple(artifacts))
    with pytest.raises(ValueError):
        verify_publication_package(package)


def test_nonbyte_empty_size_hash_and_inventory_mismatch_are_rejected() -> None:
    package = _package()
    object.__setattr__(package.artifacts[0], "content", "text")
    with pytest.raises(ValueError, match="bytes"):
        verify_publication_package(package)

    package = _package()
    object.__setattr__(package.artifacts[0], "content", b"")
    with pytest.raises(ValueError, match="empty"):
        verify_publication_package(package)

    package = _package()
    object.__setattr__(package.artifacts[0], "byte_count", 1)
    with pytest.raises(ValueError, match="byte count"):
        verify_publication_package(package)

    package = _package()
    object.__setattr__(package.artifacts[0], "sha256", hash_bytes(b"x"))
    with pytest.raises(ValueError, match="hash"):
        verify_publication_package(package)

    package = _package()
    object.__setattr__(package.manifest, "artifacts", package.artifacts[:-1])
    with pytest.raises(ValueError, match="inventory"):
        verify_publication_package(package)


@pytest.mark.parametrize(
    "manifest_bytes",
    (
        b"\xff\n",
        b"\xef\xbb\xbf{}\n",
        b'{"a":1,"a":2}\n',
        b'{"a":NaN}\n',
        b'{\n  "a": 1\n}\n',
        b"{}\n",
    ),
)
def test_manifest_bytes_are_strictly_verified(
    manifest_bytes: bytes,
) -> None:
    package = _package()
    object.__setattr__(package, "manifest_json", manifest_bytes)
    with pytest.raises(ValueError):
        verify_publication_package(package)


def test_manifest_identity_and_object_byte_mismatch_are_rejected() -> None:
    package = _package()
    object.__setattr__(
        package.manifest, "manifest_identity", hash_bytes(b"x")
    )
    with pytest.raises(ValueError, match="manifest identity"):
        verify_publication_package(package)

    package = _package()
    document = json.loads(package.manifest_json)
    document["artifact_count"] = 8
    object.__setattr__(package, "manifest_json", canonical_json(document))
    with pytest.raises(ValueError, match="manifest"):
        verify_publication_package(package)


@pytest.mark.parametrize(
    ("field", "message"),
    (
        ("publication_aggregate_identity", "publication identity"),
        ("source_reconciled_registry_identity", "source"),
        ("publication_schema_version", "schema"),
        ("identity_contract_version", "identity contract"),
    ),
)
def test_publication_binding_mismatch_is_rejected(
    field: str, message: str
) -> None:
    package = _json_change(
        _package(),
        "publication.json",
        lambda value: value.__setitem__(
            field, 999 if "version" in field else hash_bytes(b"x")
        ),
    )
    with pytest.raises(ValueError, match=message):
        verify_publication_package(package)


@pytest.mark.parametrize(
    "name",
    ("publication.json", "summary.json", "provenance.json"),
)
def test_malformed_metadata_json_is_rejected(name: str) -> None:
    package = _with_artifact(_package(), name, b"not json\n")
    with pytest.raises(ValueError):
        verify_publication_package(package)


def test_summary_provenance_commitments_and_counts_are_reconciled() -> None:
    package = _json_change(
        _package(),
        "summary.json",
        lambda value: value.__setitem__(
            "publication_summary_identity", hash_bytes(b"x")
        ),
    )
    with pytest.raises(ValueError, match="summary identity"):
        verify_publication_package(package)

    package = _json_change(
        _package(),
        "provenance.json",
        lambda value: value.__setitem__(
            "publication_provenance_identity", hash_bytes(b"x")
        ),
    )
    with pytest.raises(ValueError, match="provenance identity"):
        verify_publication_package(package)

    package = _json_change(
        _package(),
        "summary.json",
        lambda value: value.__setitem__(
            "source_reconciled_registry_identity", hash_bytes(b"x")
        ),
    )
    with pytest.raises(ValueError, match="source"):
        verify_publication_package(package)

    package = _json_change(
        _package(),
        "provenance.json",
        lambda value: value.__setitem__("publication_schema_version", 999),
    )
    with pytest.raises(ValueError, match="schema"):
        verify_publication_package(package)

    package = _json_change(
        _package(),
        "summary.json",
        lambda value: value.__setitem__("relationship_count", 999),
    )
    with pytest.raises(ValueError, match="count"):
        verify_publication_package(package)


@pytest.mark.parametrize(
    ("mutation", "message"),
    (
        ("header", "header"),
        ("crlf", "LF"),
        ("final_lf", "final LF"),
        ("malformed", "row"),
        ("duplicate", "duplicate"),
        ("count", "count"),
        ("order", "identity inventory"),
    ),
)
def test_csv_representation_and_inventory_are_fail_closed(
    mutation: str, message: str
) -> None:
    package = _package()
    name = "relationships.csv"
    artifact = next(
        value for value in package.artifacts if value.logical_name == name
    )
    content = artifact.content
    if mutation == "header":
        content = content.replace(
            b"registry_relationship_record_identity",
            b"wrong",
            1,
        )
    elif mutation == "crlf":
        content = content.replace(b"\n", b"\r\n")
    elif mutation == "final_lf":
        content = content[:-1]
    elif mutation == "malformed":
        content = content + b"too,few\n"
    elif mutation == "duplicate":
        lines = content.splitlines(keepends=True)
        content = b"".join((lines[0], lines[1], lines[1]))
    elif mutation == "count":
        content = content.splitlines(keepends=True)[0]
    elif mutation == "order":
        lines = content.splitlines(keepends=True)
        content = b"".join((lines[0], *reversed(lines[1:])))
    package = _with_artifact(package, name, content)
    with pytest.raises(ValueError, match=message):
        verify_publication_package(package)


@pytest.mark.parametrize(
    ("name", "column", "message"),
    (
        ("relationships.csv", 8, "unknown evidence binding"),
        ("evidence_binding_members.csv", 1, "unknown binding"),
        ("evidence_binding_members.csv", 2, "unknown evidence reference"),
        ("relationships.csv", 4, "missing disposition"),
    ),
)
def test_required_foreign_keys_are_verified(
    name: str, column: int, message: str
) -> None:
    package = _csv_change(
        _package(),
        name,
        lambda rows: rows[1].__setitem__(column, "unknown"),
    )
    with pytest.raises(ValueError, match=message):
        verify_publication_package(package)


def test_member_requires_a_published_disposition() -> None:
    identity = hash_bytes(b"member")
    package = _csv_change(
        _package(),
        "registry_members.csv",
        lambda rows: rows.append(
            [
                identity,
                "unknown",
                hash_bytes(b"validation-authority"),
                hash_bytes(b"validation-record"),
                "AUTHORITATIVE_VALIDATED_MEMBER",
                hash_bytes(b"provenance"),
            ]
        ),
    )
    package = _json_change(
        package,
        "summary.json",
        lambda value: value.__setitem__("member_count", 1),
    )
    package = _json_change(
        package,
        "publication.json",
        lambda value: value.__setitem__("member_identities", [identity]),
    )
    with pytest.raises(ValueError, match="missing disposition"):
        verify_publication_package(package)
