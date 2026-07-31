from __future__ import annotations

import csv
import io
import json
from dataclasses import FrozenInstanceError
from datetime import datetime

import pytest

import src.research.analysis.publication_serializer as serializer_module
from src.research.analysis.publication_builder import PublicationBuilder
from src.research.analysis.publication_serializer import (
    SerializedPublication,
    serialize_dispositions,
    serialize_evidence_binding_members,
    serialize_evidence_bindings,
    serialize_evidence_references,
    serialize_provenance,
    serialize_publication,
    serialize_publication_inventory,
    serialize_registry_members,
    serialize_relationships,
    serialize_summary,
)
from src.research.analysis.registry_reconciliation import RegistryReconciler
from tests.research.analysis.test_registry_reconciliation import (
    _authority,
    _registry,
    _sha,
)


def _aggregate():
    registry = _registry()
    reconciled = RegistryReconciler().reconcile_successfully(
        registry=registry,
        authority=_authority(registry),
    )
    return PublicationBuilder().build(reconciled)


def test_csv_headers_column_order_empty_collection_and_lf() -> None:
    aggregate = _aggregate()

    assert serialize_registry_members(aggregate) == (
        b"registry_member_record_identity,candidate_identity,"
        b"validation_authority_identity,validation_record_identity,"
        b"membership_disposition,provenance_identity\n"
    )
    assert serialize_dispositions(aggregate).splitlines()[0] == (
        b"published_disposition_identity,candidate_identity,disposition,"
        b"disposition_authority_identity,provenance_identity,"
        b"identity_contract_version"
    )
    for value in (
        serialize_relationships(aggregate),
        serialize_evidence_references(aggregate),
        serialize_evidence_bindings(aggregate),
        serialize_evidence_binding_members(aggregate),
    ):
        assert value.endswith(b"\n")
        assert b"\r" not in value


def test_csv_preserves_row_order_and_encodes_tuple_as_compact_json() -> None:
    aggregate = _aggregate()
    output = serialize_relationships(aggregate)
    identities = tuple(
        line.split(b",", 1)[0] for line in output.splitlines()[1:]
    )

    assert identities == tuple(
        value.registry_relationship_record_identity.encode("utf-8")
        for value in aggregate.relationships
    )
    assert b"[" in output
    assert b"]" in output
    assert b"[" + b" " not in output


def test_csv_quotes_embedded_commas_and_quotes_and_emits_utf8(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    aggregate = _aggregate()
    reference = aggregate.evidence_references[0]
    object.__setattr__(
        reference,
        "evidence_object_key",
        ('comma,value', 'quote"value', "éไทย"),
    )
    monkeypatch.setattr(
        serializer_module,
        "verify_publication_identities",
        lambda value: value,
    )

    output = serialize_evidence_references(aggregate)
    assert b'comma,value' in output
    assert "éไทย".encode("utf-8") in output
    assert b"\r" not in output
    rows = tuple(
        csv.DictReader(io.StringIO(output.decode("utf-8"), newline=""))
    )
    assert json.loads(rows[0]["evidence_object_key"]) == [
        "comma,value",
        'quote"value',
        "éไทย",
    ]


def test_json_is_compact_sorted_utf8_and_exact() -> None:
    aggregate = _aggregate()
    summary = aggregate.summary
    expected = (
        "{"
        f'"disposition_count":{summary.disposition_count},'
        f'"evidence_binding_count":{summary.evidence_binding_count},'
        '"evidence_binding_member_count":'
        f"{summary.evidence_binding_member_count},"
        f'"evidence_reference_count":{summary.evidence_reference_count},'
        f'"identity_contract_version":{summary.identity_contract_version},'
        f'"member_count":{summary.member_count},'
        f'"publication_summary_identity":"'
        f'{summary.publication_summary_identity}",'
        f'"relationship_count":{summary.relationship_count},'
        f'"source_reconciled_registry_identity":"'
        f'{summary.source_reconciled_registry_identity}"'
        "}\n"
    ).encode("utf-8")

    assert serialize_summary(aggregate) == expected
    assert serialize_provenance(aggregate).endswith(b"}\n")
    assert b": " not in serialize_publication_inventory(aggregate)
    assert b", " not in serialize_publication_inventory(aggregate)


def test_unicode_nfc_is_accepted_and_non_nfc_is_rejected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    aggregate = _aggregate()
    reference = aggregate.evidence_references[0]
    object.__setattr__(reference, "evidence_object_key", ("é",))
    monkeypatch.setattr(
        serializer_module,
        "verify_publication_identities",
        lambda value: value,
    )
    assert "é".encode("utf-8") in serialize_evidence_references(
        aggregate
    )

    object.__setattr__(reference, "evidence_object_key", ("e\u0301",))
    with pytest.raises(ValueError, match="NFC"):
        serialize_evidence_references(aggregate)


@pytest.mark.parametrize(
    "invalid",
    (
        "\ud800",
        1.5,
        datetime(2026, 1, 1),
    ),
)
def test_rejects_surrogates_floats_and_timestamps(
    invalid: object,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    aggregate = _aggregate()
    object.__setattr__(
        aggregate.evidence_references[0],
        "evidence_object_key",
        (invalid,),
    )
    monkeypatch.setattr(
        serializer_module,
        "verify_publication_identities",
        lambda value: value,
    )

    with pytest.raises(ValueError):
        serialize_evidence_references(aggregate)


def test_every_entry_point_invokes_identity_verification(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    aggregate = _aggregate()
    calls: list[object] = []

    def verify(value):
        calls.append(value)
        return value

    monkeypatch.setattr(
        serializer_module, "verify_publication_identities", verify
    )
    functions = (
        serialize_registry_members,
        serialize_dispositions,
        serialize_relationships,
        serialize_evidence_references,
        serialize_evidence_bindings,
        serialize_evidence_binding_members,
        serialize_summary,
        serialize_provenance,
        serialize_publication_inventory,
        serialize_publication,
    )
    for function in functions:
        function(aggregate)
    assert calls == [aggregate] * len(functions)


def test_rejects_unsupported_schema_and_mutated_identity() -> None:
    aggregate = _aggregate()
    object.__setattr__(aggregate, "publication_schema_version", 2)
    with pytest.raises(ValueError, match="schema"):
        serialize_publication(aggregate)

    aggregate = _aggregate()
    object.__setattr__(
        aggregate, "publication_aggregate_identity", _sha("9")
    )
    with pytest.raises(ValueError, match="identity"):
        serialize_publication(aggregate)


def test_duplicate_identity_is_rejected() -> None:
    aggregate = _aggregate()
    object.__setattr__(
        aggregate,
        "relationships",
        (aggregate.relationships[0], aggregate.relationships[0]),
    )
    with pytest.raises(ValueError, match="duplicate"):
        serialize_publication(aggregate)


def test_serialization_is_repeatable_complete_and_nonmutating() -> None:
    aggregate = _aggregate()
    before = repr(aggregate)

    first = serialize_publication(aggregate)
    second = serialize_publication(aggregate)

    assert isinstance(first, SerializedPublication)
    assert first == second
    assert repr(aggregate) == before
    assert all(
        isinstance(getattr(first, field), bytes)
        for field in first.__dataclass_fields__
    )
    assert len(first.__dataclass_fields__) == 9
    with pytest.raises(FrozenInstanceError):
        first.summary_json = b""  # type: ignore[misc]
