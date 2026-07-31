from __future__ import annotations

import csv
import io
import json
import unicodedata
from dataclasses import dataclass, fields, is_dataclass, replace
from enum import Enum

from src.research.analysis.publication_domain import (
    PublicationAggregate,
)
from src.research.analysis.publication_identity import (
    verify_publication_identities,
)


@dataclass(frozen=True)
class SerializedPublication:
    registry_members_csv: bytes
    dispositions_csv: bytes
    relationships_csv: bytes
    evidence_references_csv: bytes
    evidence_bindings_csv: bytes
    evidence_binding_members_csv: bytes
    summary_json: bytes
    provenance_json: bytes
    publication_json: bytes


def _validate_text(value: str) -> None:
    if any(0xD800 <= ord(character) <= 0xDFFF for character in value):
        raise ValueError("Unicode surrogate is not serializable")
    if unicodedata.normalize("NFC", value) != value:
        raise ValueError("text must already use NFC")


def _validate_primitive(value: object) -> None:
    if value is None:
        return
    if isinstance(value, Enum):
        _validate_primitive(value.value)
        return
    if isinstance(value, str):
        _validate_text(value)
        return
    if isinstance(value, bool):
        return
    if isinstance(value, int):
        return
    if isinstance(value, (tuple, list)):
        for item in value:
            _validate_primitive(item)
        return
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise ValueError("JSON object keys must be strings")
            _validate_text(key)
            _validate_primitive(item)
        return
    if is_dataclass(value) and not isinstance(value, type):
        for field in fields(value):
            _validate_primitive(getattr(value, field.name))
        return
    raise ValueError(
        f"unsupported serialization primitive: {type(value).__name__}"
    )


def _revalidate_domain(aggregate: PublicationAggregate) -> None:
    PublicationAggregate(
        publication_aggregate_identity=(
            aggregate.publication_aggregate_identity
        ),
        source_reconciled_registry_identity=(
            aggregate.source_reconciled_registry_identity
        ),
        publication_schema_version=aggregate.publication_schema_version,
        identity_contract_version=aggregate.identity_contract_version,
        members=tuple(replace(value) for value in aggregate.members),
        dispositions=tuple(
            replace(value) for value in aggregate.dispositions
        ),
        relationships=tuple(
            replace(value) for value in aggregate.relationships
        ),
        evidence_references=tuple(
            replace(value) for value in aggregate.evidence_references
        ),
        evidence_bindings=tuple(
            replace(value) for value in aggregate.evidence_bindings
        ),
        evidence_binding_members=tuple(
            replace(value)
            for value in aggregate.evidence_binding_members
        ),
        summary=replace(aggregate.summary),
        provenance=replace(aggregate.provenance),
    )


def _validate(aggregate: PublicationAggregate) -> None:
    if not isinstance(aggregate, PublicationAggregate):
        raise ValueError("serializer requires PublicationAggregate")
    _revalidate_domain(aggregate)
    verify_publication_identities(aggregate)
    _validate_primitive(aggregate)


def _format_csv_value(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, Enum):
        return str(value.value)
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, str):
        return value
    if isinstance(value, tuple):
        return json.dumps(
            value,
            allow_nan=False,
            ensure_ascii=False,
            separators=(",", ":"),
        )
    raise ValueError(
        f"unsupported CSV primitive: {type(value).__name__}"
    )


def _csv_bytes(
    header: tuple[str, ...],
    rows: tuple[tuple[object, ...], ...],
) -> bytes:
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
    writer.writerow(header)
    for row in rows:
        if len(row) != len(header):
            raise ValueError("CSV row does not match frozen column schema")
        writer.writerow(tuple(_format_csv_value(value) for value in row))
    return output.getvalue().encode("utf-8")


def _json_bytes(value: object) -> bytes:
    _validate_primitive(value)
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


def _registry_members(aggregate: PublicationAggregate) -> bytes:
    return _csv_bytes(
        (
            "registry_member_record_identity",
            "candidate_identity",
            "validation_authority_identity",
            "validation_record_identity",
            "membership_disposition",
            "provenance_identity",
        ),
        tuple(
            (
                value.registry_member_record_identity,
                value.candidate_identity,
                value.validation_authority_identity,
                value.validation_record_identity,
                value.membership_disposition,
                value.provenance_identity,
            )
            for value in aggregate.members
        ),
    )


def _dispositions(aggregate: PublicationAggregate) -> bytes:
    return _csv_bytes(
        (
            "published_disposition_identity",
            "candidate_identity",
            "disposition",
            "disposition_authority_identity",
            "provenance_identity",
            "identity_contract_version",
        ),
        tuple(
            (
                value.published_disposition_identity,
                value.candidate_identity,
                value.disposition,
                value.disposition_authority_identity,
                value.provenance_identity,
                value.identity_contract_version,
            )
            for value in aggregate.dispositions
        ),
    )


def _relationships(aggregate: PublicationAggregate) -> bytes:
    return _csv_bytes(
        (
            "registry_relationship_record_identity",
            "semantic_relationship_identity",
            "relationship_type",
            "semantic_key",
            "subject_candidate_identity",
            "object_identity",
            "relationship_authority_identity",
            "completeness_policy",
            "evidence_binding_identity",
        ),
        tuple(
            (
                value.registry_relationship_record_identity,
                value.semantic_relationship_identity,
                value.relationship_type,
                value.semantic_key,
                value.subject_candidate_identity,
                value.object_identity,
                value.relationship_authority_identity,
                value.completeness_policy,
                value.evidence_binding_identity,
            )
            for value in aggregate.relationships
        ),
    )


def _evidence_references(aggregate: PublicationAggregate) -> bytes:
    return _csv_bytes(
        (
            "evidence_reference_identity",
            "evidence_authority_identity",
            "evidence_object_type",
            "evidence_object_key",
        ),
        tuple(
            (
                value.evidence_reference_identity,
                value.evidence_authority_identity,
                value.evidence_object_type,
                value.evidence_object_key,
            )
            for value in aggregate.evidence_references
        ),
    )


def _evidence_bindings(aggregate: PublicationAggregate) -> bytes:
    return _csv_bytes(
        (
            "evidence_binding_identity",
            "evidence_authority_identity",
            "witness_count",
        ),
        tuple(
            (
                value.evidence_binding_identity,
                value.evidence_authority_identity,
                value.witness_count,
            )
            for value in aggregate.evidence_bindings
        ),
    )


def _evidence_binding_members(
    aggregate: PublicationAggregate,
) -> bytes:
    return _csv_bytes(
        (
            "binding_member_identity",
            "evidence_binding_identity",
            "evidence_reference_identity",
            "witness_ordinal",
            "identity_contract_version",
        ),
        tuple(
            (
                value.binding_member_identity,
                value.evidence_binding_identity,
                value.evidence_reference_identity,
                value.witness_ordinal,
                value.identity_contract_version,
            )
            for value in aggregate.evidence_binding_members
        ),
    )


def _summary(aggregate: PublicationAggregate) -> bytes:
    value = aggregate.summary
    return _json_bytes(
        {
            "publication_summary_identity": (
                value.publication_summary_identity
            ),
            "source_reconciled_registry_identity": (
                value.source_reconciled_registry_identity
            ),
            "member_count": value.member_count,
            "disposition_count": value.disposition_count,
            "relationship_count": value.relationship_count,
            "evidence_reference_count": value.evidence_reference_count,
            "evidence_binding_count": value.evidence_binding_count,
            "evidence_binding_member_count": (
                value.evidence_binding_member_count
            ),
            "identity_contract_version": value.identity_contract_version,
        }
    )


def _provenance(aggregate: PublicationAggregate) -> bytes:
    value = aggregate.provenance
    return _json_bytes(
        {
            "publication_provenance_identity": (
                value.publication_provenance_identity
            ),
            "source_reconciled_registry_identity": (
                value.source_reconciled_registry_identity
            ),
            "registry_aggregate_identity": (
                value.registry_aggregate_identity
            ),
            "authority_inventory_identity": (
                value.authority_inventory_identity
            ),
            "attested_reconciliation_identity": (
                value.attested_reconciliation_identity
            ),
            "publication_schema_version": (
                value.publication_schema_version
            ),
            "identity_contract_version": value.identity_contract_version,
        }
    )


def _publication_inventory(aggregate: PublicationAggregate) -> bytes:
    return _json_bytes(
        {
            "publication_aggregate_identity": (
                aggregate.publication_aggregate_identity
            ),
            "source_reconciled_registry_identity": (
                aggregate.source_reconciled_registry_identity
            ),
            "publication_schema_version": (
                aggregate.publication_schema_version
            ),
            "identity_contract_version": (
                aggregate.identity_contract_version
            ),
            "member_identities": [
                value.registry_member_record_identity
                for value in aggregate.members
            ],
            "disposition_identities": [
                value.published_disposition_identity
                for value in aggregate.dispositions
            ],
            "relationship_identities": [
                value.registry_relationship_record_identity
                for value in aggregate.relationships
            ],
            "evidence_reference_identities": [
                value.evidence_reference_identity
                for value in aggregate.evidence_references
            ],
            "evidence_binding_identities": [
                value.evidence_binding_identity
                for value in aggregate.evidence_bindings
            ],
            "binding_member_identities": [
                value.binding_member_identity
                for value in aggregate.evidence_binding_members
            ],
            "publication_summary_identity": (
                aggregate.summary.publication_summary_identity
            ),
            "publication_provenance_identity": (
                aggregate.provenance.publication_provenance_identity
            ),
        }
    )


def serialize_registry_members(
    aggregate: PublicationAggregate,
) -> bytes:
    _validate(aggregate)
    return _registry_members(aggregate)


def serialize_dispositions(aggregate: PublicationAggregate) -> bytes:
    _validate(aggregate)
    return _dispositions(aggregate)


def serialize_relationships(aggregate: PublicationAggregate) -> bytes:
    _validate(aggregate)
    return _relationships(aggregate)


def serialize_evidence_references(
    aggregate: PublicationAggregate,
) -> bytes:
    _validate(aggregate)
    return _evidence_references(aggregate)


def serialize_evidence_bindings(
    aggregate: PublicationAggregate,
) -> bytes:
    _validate(aggregate)
    return _evidence_bindings(aggregate)


def serialize_evidence_binding_members(
    aggregate: PublicationAggregate,
) -> bytes:
    _validate(aggregate)
    return _evidence_binding_members(aggregate)


def serialize_summary(aggregate: PublicationAggregate) -> bytes:
    _validate(aggregate)
    return _summary(aggregate)


def serialize_provenance(aggregate: PublicationAggregate) -> bytes:
    _validate(aggregate)
    return _provenance(aggregate)


def serialize_publication_inventory(
    aggregate: PublicationAggregate,
) -> bytes:
    _validate(aggregate)
    return _publication_inventory(aggregate)


def serialize_publication(
    aggregate: PublicationAggregate,
) -> SerializedPublication:
    _validate(aggregate)
    return SerializedPublication(
        registry_members_csv=_registry_members(aggregate),
        dispositions_csv=_dispositions(aggregate),
        relationships_csv=_relationships(aggregate),
        evidence_references_csv=_evidence_references(aggregate),
        evidence_bindings_csv=_evidence_bindings(aggregate),
        evidence_binding_members_csv=(
            _evidence_binding_members(aggregate)
        ),
        summary_json=_summary(aggregate),
        provenance_json=_provenance(aggregate),
        publication_json=_publication_inventory(aggregate),
    )
