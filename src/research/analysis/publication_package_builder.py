from __future__ import annotations

from src.research.analysis.publication_package_contract import (
    ARTIFACT_SPECIFICATIONS,
    PUBLICATION_PACKAGE_VERSION,
    SERIALIZED_PUBLICATION_CONTRACT_VERSION,
    canonical_json,
    manifest_document,
    publication_metadata,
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
)
from src.research.analysis.publication_serializer import (
    SerializedPublication,
)
from src.research.analysis.publication_package_verifier import (
    verify_publication_package,
)

class PublicationPackageBuilder:
    def build(
        self, serialized: SerializedPublication
    ) -> ImmutablePublicationPackage:
        if not isinstance(serialized, SerializedPublication):
            raise ValueError(
                "PublicationPackageBuilder requires SerializedPublication"
            )
        metadata = publication_metadata(serialized.publication_json)
        artifacts = tuple(
            PublicationArtifact(
                ordinal=specification.ordinal,
                logical_name=specification.logical_name,
                media_type=specification.media_type,
                byte_count=len(content),
                sha256=hash_bytes(content),
                content=content,
            )
            for specification in ARTIFACT_SPECIFICATIONS
            for content in (
                getattr(
                    serialized,
                    specification.serialized_field_name,
                ),
            )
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
            manifest_json=canonical_json(manifest_document(manifest)),
        )
        return verify_publication_package(package)
