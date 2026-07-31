from __future__ import annotations

import builtins
import json

import pytest

from src.research.analysis.publication_builder import PublicationBuilder
from src.research.analysis.publication_package_builder import (
    PublicationPackageBuilder,
)
from src.research.analysis.publication_package_identity import hash_bytes
from src.research.analysis.publication_package_verifier import (
    verify_publication_package,
)
from src.research.analysis.publication_serializer import (
    SerializedPublication,
    serialize_publication,
)
from src.research.analysis.registry_reconciliation import RegistryReconciler
from tests.research.analysis.test_registry_reconciliation import (
    _authority,
    _registry,
)


NAMES = (
    "registry_members.csv",
    "dispositions.csv",
    "relationships.csv",
    "evidence_references.csv",
    "evidence_bindings.csv",
    "evidence_binding_members.csv",
    "summary.json",
    "provenance.json",
    "publication.json",
)


def _serialized() -> SerializedPublication:
    registry = _registry()
    reconciled = RegistryReconciler().reconcile_successfully(
        registry=registry,
        authority=_authority(registry),
    )
    return serialize_publication(PublicationBuilder().build(reconciled))


def _replace_publication_json(
    serialized: SerializedPublication,
    transform,
) -> SerializedPublication:
    values = dict(vars(serialized))
    document = json.loads(serialized.publication_json)
    transform(document)
    values["publication_json"] = (
        json.dumps(
            document,
            ensure_ascii=False,
            allow_nan=False,
            separators=(",", ":"),
            sort_keys=True,
        )
        + "\n"
    ).encode("utf-8")
    return SerializedPublication(**values)


def test_builder_maps_exact_artifacts_metadata_and_manifest() -> None:
    serialized = _serialized()
    package = PublicationPackageBuilder().build(serialized)

    assert tuple(value.logical_name for value in package.artifacts) == NAMES
    assert tuple(value.ordinal for value in package.artifacts) == tuple(
        range(9)
    )
    assert package.manifest.artifact_count == 9
    assert package.manifest.artifacts == package.artifacts
    assert package.manifest_json.endswith(b"}\n")
    assert b": " not in package.manifest_json
    for artifact in package.artifacts:
        assert artifact.byte_count == len(artifact.content)
        assert artifact.sha256 == hash_bytes(artifact.content)
    assert verify_publication_package(package) is package


def test_builder_extracts_publication_metadata() -> None:
    serialized = _serialized()
    document = json.loads(serialized.publication_json)
    manifest = PublicationPackageBuilder().build(serialized).manifest

    assert manifest.publication_aggregate_identity == (
        document["publication_aggregate_identity"]
    )
    assert manifest.source_reconciled_registry_identity == (
        document["source_reconciled_registry_identity"]
    )
    assert manifest.publication_schema_version == (
        document["publication_schema_version"]
    )
    assert manifest.publication_identity_contract_version == (
        document["identity_contract_version"]
    )


def test_builder_is_deterministic_and_uses_no_filesystem(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    serialized = _serialized()

    def forbidden(*args, **kwargs):
        raise AssertionError("filesystem access is prohibited")

    monkeypatch.setattr(builtins, "open", forbidden)
    first = PublicationPackageBuilder().build(serialized)
    second = PublicationPackageBuilder().build(serialized)
    assert first == second


def test_verifier_detects_artifact_and_manifest_mutation() -> None:
    package = PublicationPackageBuilder().build(_serialized())
    object.__setattr__(package.artifacts[0], "content", b"changed\n")
    with pytest.raises(ValueError, match="artifact"):
        verify_publication_package(package)

    package = PublicationPackageBuilder().build(_serialized())
    object.__setattr__(package.manifest, "manifest_identity", hash_bytes(b"x"))
    with pytest.raises(ValueError, match="manifest identity"):
        verify_publication_package(package)


def test_verifier_rejects_duplicate_artifact() -> None:
    package = PublicationPackageBuilder().build(_serialized())
    object.__setattr__(
        package,
        "artifacts",
        (package.artifacts[0],) * 9,
    )
    with pytest.raises(ValueError, match="duplicate"):
        verify_publication_package(package)


def test_builder_rejects_unsupported_publication_version() -> None:
    serialized = _replace_publication_json(
        _serialized(),
        lambda value: value.__setitem__("publication_schema_version", 2),
    )
    with pytest.raises(ValueError, match="version"):
        PublicationPackageBuilder().build(serialized)


@pytest.mark.parametrize(
    "publication_json",
    (
        b"not json\n",
        b'{"duplicate":1,"duplicate":2}\n',
        b'{\n  "publication_aggregate_identity": "x"\n}\n',
    ),
)
def test_builder_rejects_malformed_or_noncanonical_publication_json(
    publication_json: bytes,
) -> None:
    values = dict(vars(_serialized()))
    values["publication_json"] = publication_json
    with pytest.raises(ValueError):
        PublicationPackageBuilder().build(SerializedPublication(**values))
