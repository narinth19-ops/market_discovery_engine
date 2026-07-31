from __future__ import annotations

from dataclasses import replace

import pytest

import src.research.analysis.publication_builder as builder_module
from src.research.analysis.publication_builder import PublicationBuilder
from src.research.analysis.publication_identity import (
    verify_publication_identities,
)
from src.research.analysis.registry_reconciliation import RegistryReconciler
from tests.research.analysis.test_registry_reconciliation import (
    SUBJECT,
    _authority,
    _registry,
    _sha,
)


def _reconciled():
    registry = _registry()
    return RegistryReconciler().reconcile_successfully(
        registry=registry,
        authority=_authority(registry),
    )


def test_builder_verifies_gate_and_constructs_complete_aggregate(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    source = _reconciled()
    calls: list[object] = []
    original = builder_module.verify_reconciled_registry

    def verify(value):
        calls.append(value)
        return original(value)

    monkeypatch.setattr(
        builder_module, "verify_reconciled_registry", verify
    )
    aggregate = PublicationBuilder().build(source)

    assert calls == [source]
    assert aggregate.source_reconciled_registry_identity == (
        source.reconciled_registry_identity
    )
    assert len(aggregate.members) == 0
    assert len(aggregate.dispositions) == 1
    assert len(aggregate.relationships) == 2
    assert len(aggregate.evidence_references) == 1
    assert len(aggregate.evidence_bindings) == 1
    assert len(aggregate.evidence_binding_members) == 1
    assert aggregate.dispositions[0].candidate_identity == SUBJECT
    assert verify_publication_identities(aggregate) is aggregate


def test_builder_invokes_identity_calculator(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[str] = []
    original = builder_module.compute_publication_disposition_identity

    def compute(**values):
        calls.append(values["candidate_identity"])
        return original(**values)

    monkeypatch.setattr(
        builder_module,
        "compute_publication_disposition_identity",
        compute,
    )
    PublicationBuilder().build(_reconciled())
    assert calls == [SUBJECT]


def test_builder_deduplicates_shared_references_and_bindings() -> None:
    aggregate = PublicationBuilder().build(_reconciled())
    relationship_binding_ids = {
        value.evidence_binding_identity
        for value in aggregate.relationships
    }

    assert len(relationship_binding_ids) == 1
    assert len(aggregate.evidence_bindings) == 1
    assert len(aggregate.evidence_references) == 1
    assert aggregate.evidence_bindings[0].witness_count == 1


def test_builder_generates_canonical_binding_members_and_ordinals() -> None:
    aggregate = PublicationBuilder().build(_reconciled())
    members = aggregate.evidence_binding_members

    assert tuple(value.witness_ordinal for value in members) == (0,)
    assert members == tuple(
        sorted(
            members,
            key=lambda value: (
                value.evidence_binding_identity,
                value.witness_ordinal,
                value.binding_member_identity,
            ),
        )
    )


def test_builder_constructs_summary_and_attestation_provenance() -> None:
    source = _reconciled()
    aggregate = PublicationBuilder().build(source)

    assert aggregate.summary.member_count == 0
    assert aggregate.summary.disposition_count == 1
    assert aggregate.summary.relationship_count == 2
    assert aggregate.summary.evidence_reference_count == 1
    assert aggregate.summary.evidence_binding_count == 1
    assert aggregate.summary.evidence_binding_member_count == 1
    assert aggregate.provenance.registry_aggregate_identity == (
        source.registry_aggregate_identity
    )
    assert aggregate.provenance.authority_inventory_identity == (
        source.authority_inventory_identity
    )
    assert aggregate.provenance.attested_reconciliation_identity == (
        source.attested_reconciliation_identity
    )


def test_builder_output_is_independent_of_registry_iteration_order() -> None:
    source = _reconciled()
    first = PublicationBuilder().build(source)
    registry = replace(
        source.registry,
        pattern_membership_relationships=(
            source.registry.cluster_membership_relationships
        ),
        cluster_membership_relationships=(
            source.registry.pattern_membership_relationships
        ),
    )
    object.__setattr__(source, "registry", registry)

    with pytest.raises(ValueError):
        PublicationBuilder().build(source)
    assert first == PublicationBuilder().build(_reconciled())


def test_builder_rejects_invalid_input_and_failed_attestation() -> None:
    with pytest.raises(ValueError, match="ReconciledRegistry"):
        PublicationBuilder().build(object())  # type: ignore[arg-type]

    source = _reconciled()
    object.__setattr__(source, "reconciled_registry_identity", _sha("9"))
    with pytest.raises(ValueError, match="identity"):
        PublicationBuilder().build(source)


def test_builder_rejects_conflicting_reference_payload(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    source = _reconciled()
    relationships = (
        *source.registry.pattern_membership_relationships,
        *source.registry.cluster_membership_relationships,
    )
    reference = relationships[1].evidence_binding.evidence_references[0]
    object.__setattr__(reference, "evidence_object_key", ("CONFLICT",))
    monkeypatch.setattr(
        builder_module,
        "verify_reconciled_registry",
        lambda value: value,
    )

    with pytest.raises(ValueError, match="conflicting evidence reference"):
        PublicationBuilder().build(source)
