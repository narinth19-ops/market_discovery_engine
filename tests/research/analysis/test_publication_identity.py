from __future__ import annotations

from dataclasses import replace

import pytest

from src.research.analysis.publication_identity import (
    PUBLICATION_AGGREGATE_IDENTITY_CONTRACT_VERSION,
    compute_binding_member_identity,
    compute_publication_aggregate_identity,
    compute_publication_disposition_identity,
    compute_publication_provenance_identity,
    compute_publication_summary_identity,
    verify_publication_identities,
)
from src.research.analysis.registry_disposition_domain import (
    RegistryDisposition,
)
from tests.research.analysis.test_publication_domain import (
    _aggregate,
    _provenance,
    _sha,
    _summary,
)


def test_publication_identity_formulas_are_deterministic_and_sensitive() -> None:
    arguments = {
        "candidate_identity": "session=London",
        "disposition": RegistryDisposition.NON_MEMBER,
        "disposition_authority_identity": _sha("1"),
        "provenance_identity": _sha("2"),
    }
    first = compute_publication_disposition_identity(**arguments)
    assert first == compute_publication_disposition_identity(**arguments)
    assert first != compute_publication_disposition_identity(
        **{**arguments, "candidate_identity": "session=NewYork"}
    )


def test_binding_member_identity_commits_to_ordinal_and_version() -> None:
    first = compute_binding_member_identity(
        evidence_binding_identity=_sha("1"),
        evidence_reference_identity=_sha("2"),
        witness_ordinal=0,
    )
    assert first != compute_binding_member_identity(
        evidence_binding_identity=_sha("1"),
        evidence_reference_identity=_sha("2"),
        witness_ordinal=1,
    )
    assert first != compute_binding_member_identity(
        evidence_binding_identity=_sha("1"),
        evidence_reference_identity=_sha("2"),
        witness_ordinal=0,
        identity_contract_version=2,
    )


def test_summary_and_provenance_identity_payloads_are_sensitive() -> None:
    summary = _summary()
    first = compute_publication_summary_identity(
        source_reconciled_registry_identity=(
            summary.source_reconciled_registry_identity
        ),
        member_count=summary.member_count,
        disposition_count=summary.disposition_count,
        relationship_count=summary.relationship_count,
        evidence_reference_count=summary.evidence_reference_count,
        evidence_binding_count=summary.evidence_binding_count,
        evidence_binding_member_count=(
            summary.evidence_binding_member_count
        ),
    )
    assert first != compute_publication_summary_identity(
        source_reconciled_registry_identity=(
            summary.source_reconciled_registry_identity
        ),
        member_count=summary.member_count + 1,
        disposition_count=summary.disposition_count,
        relationship_count=summary.relationship_count,
        evidence_reference_count=summary.evidence_reference_count,
        evidence_binding_count=summary.evidence_binding_count,
        evidence_binding_member_count=(
            summary.evidence_binding_member_count
        ),
    )

    provenance = _provenance()
    identity = compute_publication_provenance_identity(
        source_reconciled_registry_identity=(
            provenance.source_reconciled_registry_identity
        ),
        registry_aggregate_identity=provenance.registry_aggregate_identity,
        authority_inventory_identity=provenance.authority_inventory_identity,
        attested_reconciliation_identity=(
            provenance.attested_reconciliation_identity
        ),
        publication_schema_version=provenance.publication_schema_version,
    )
    assert identity != compute_publication_provenance_identity(
        source_reconciled_registry_identity=(
            provenance.source_reconciled_registry_identity
        ),
        registry_aggregate_identity=provenance.registry_aggregate_identity,
        authority_inventory_identity=provenance.authority_inventory_identity,
        attested_reconciliation_identity=(
            provenance.attested_reconciliation_identity
        ),
        publication_schema_version=2,
    )


def test_aggregate_identity_is_order_independent_and_version_sensitive() -> None:
    arguments = {
        "source_reconciled_registry_identity": _sha("1"),
        "publication_schema_version": 1,
        "member_identities": (_sha("3"), _sha("2")),
        "disposition_identities": (_sha("5"), _sha("4")),
        "relationship_identities": (_sha("7"), _sha("6")),
        "evidence_reference_identities": (_sha("9"), _sha("8")),
        "evidence_binding_identities": (_sha("b"), _sha("a")),
        "binding_member_identities": (_sha("d"), _sha("c")),
        "summary_identity": _sha("e"),
        "provenance_identity": _sha("f"),
    }
    first = compute_publication_aggregate_identity(**arguments)
    reversed_arguments = {
        **arguments,
        "member_identities": tuple(
            reversed(arguments["member_identities"])
        ),
        "relationship_identities": tuple(
            reversed(arguments["relationship_identities"])
        ),
    }
    assert first == compute_publication_aggregate_identity(
        **reversed_arguments
    )
    assert first != compute_publication_aggregate_identity(
        **arguments,
        identity_contract_version=(
            PUBLICATION_AGGREGATE_IDENTITY_CONTRACT_VERSION + 1
        ),
    )


def test_verifier_recomputes_every_publication_owned_identity() -> None:
    aggregate = _aggregate_with_calculated_identities()
    assert verify_publication_identities(aggregate) is aggregate

    object.__setattr__(
        aggregate.dispositions[0],
        "published_disposition_identity",
        _sha("9"),
    )
    with pytest.raises(ValueError, match="disposition identity"):
        verify_publication_identities(aggregate)


def _aggregate_with_calculated_identities():
    aggregate = _aggregate()
    disposition = aggregate.dispositions[0]
    disposition = replace(
        disposition,
        published_disposition_identity=(
            compute_publication_disposition_identity(
                candidate_identity=disposition.candidate_identity,
                disposition=disposition.disposition,
                disposition_authority_identity=(
                    disposition.disposition_authority_identity
                ),
                provenance_identity=disposition.provenance_identity,
            )
        ),
    )
    member = aggregate.evidence_binding_members[0]
    member = replace(
        member,
        binding_member_identity=compute_binding_member_identity(
            evidence_binding_identity=member.evidence_binding_identity,
            evidence_reference_identity=member.evidence_reference_identity,
            witness_ordinal=member.witness_ordinal,
        ),
    )
    summary = aggregate.summary
    summary = replace(
        summary,
        publication_summary_identity=compute_publication_summary_identity(
            source_reconciled_registry_identity=(
                summary.source_reconciled_registry_identity
            ),
            member_count=summary.member_count,
            disposition_count=summary.disposition_count,
            relationship_count=summary.relationship_count,
            evidence_reference_count=summary.evidence_reference_count,
            evidence_binding_count=summary.evidence_binding_count,
            evidence_binding_member_count=(
                summary.evidence_binding_member_count
            ),
        ),
    )
    provenance = aggregate.provenance
    provenance = replace(
        provenance,
        publication_provenance_identity=(
            compute_publication_provenance_identity(
                source_reconciled_registry_identity=(
                    provenance.source_reconciled_registry_identity
                ),
                registry_aggregate_identity=(
                    provenance.registry_aggregate_identity
                ),
                authority_inventory_identity=(
                    provenance.authority_inventory_identity
                ),
                attested_reconciliation_identity=(
                    provenance.attested_reconciliation_identity
                ),
                publication_schema_version=(
                    provenance.publication_schema_version
                ),
            )
        ),
    )
    values = {
        "source_reconciled_registry_identity": (
            aggregate.source_reconciled_registry_identity
        ),
        "publication_schema_version": aggregate.publication_schema_version,
        "member_identities": tuple(
            value.registry_member_record_identity
            for value in aggregate.members
        ),
        "disposition_identities": (
            disposition.published_disposition_identity,
        ),
        "relationship_identities": tuple(
            value.registry_relationship_record_identity
            for value in aggregate.relationships
        ),
        "evidence_reference_identities": tuple(
            value.evidence_reference_identity
            for value in aggregate.evidence_references
        ),
        "evidence_binding_identities": tuple(
            value.evidence_binding_identity
            for value in aggregate.evidence_bindings
        ),
        "binding_member_identities": (member.binding_member_identity,),
        "summary_identity": summary.publication_summary_identity,
        "provenance_identity": provenance.publication_provenance_identity,
    }
    return replace(
        aggregate,
        publication_aggregate_identity=(
            compute_publication_aggregate_identity(**values)
        ),
        dispositions=(disposition,),
        evidence_binding_members=(member,),
        summary=summary,
        provenance=provenance,
    )
