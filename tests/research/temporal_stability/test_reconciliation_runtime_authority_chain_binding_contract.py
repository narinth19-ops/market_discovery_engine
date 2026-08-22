"""Semantic contract for reconciliation runtime authority identity chain."""

from __future__ import annotations

from dataclasses import replace
import hashlib

import pytest

from src.research.temporal_stability.runtime_observation_authority import (
    build_runtime_authority_request,
    build_runtime_observation_authority,
    issue_runtime_authority,
    verify_runtime_authority_evidence,
)


def _identity(label: str) -> str:
    return "sha256:" + hashlib.sha256(label.encode("utf-8")).hexdigest()


def _request():
    return build_runtime_authority_request(
        source_id="S08",
        execution_identity=_identity("execution"),
        scientific_run_identity=_identity("scientific-run"),
        implementation_identity=_identity("implementation"),
        package_instance_identity=_identity("package-instance"),
        generation_provenance_identity=_identity("generation"),
        frozen_input_identities=(_identity("input"),),
        operational_root_fingerprint="opaque-root",
        requested_inventory=("a.txt",),
    )


def test_execution_identity_is_bound_through_request_evidence_and_authority() -> None:
    request = _request()
    evidence = issue_runtime_authority(request)
    authority = verify_runtime_authority_evidence(request, evidence)

    assert authority.execution_identity == request.execution_identity
    assert authority.issuer_evidence_identity == evidence.evidence_identity


def test_changed_execution_identity_changes_request_identity() -> None:
    request = _request()

    changed = build_runtime_authority_request(
        source_id=request.source_id,
        execution_identity=_identity("changed-execution"),
        scientific_run_identity=request.scientific_run_identity,
        implementation_identity=request.implementation_identity,
        package_instance_identity=request.package_instance_identity,
        generation_provenance_identity=request.generation_provenance_identity,
        frozen_input_identities=request.frozen_input_identities,
        operational_root_fingerprint=request.operational_root_fingerprint,
        requested_inventory=request.requested_inventory,
    )

    assert changed.execution_identity != request.execution_identity
    assert changed.request_identity != request.request_identity


def test_changed_request_identity_changes_issued_evidence_identity() -> None:
    request = _request()
    evidence = issue_runtime_authority(request)

    changed_request = build_runtime_authority_request(
        source_id=request.source_id,
        execution_identity=_identity("changed-execution"),
        scientific_run_identity=request.scientific_run_identity,
        implementation_identity=request.implementation_identity,
        package_instance_identity=request.package_instance_identity,
        generation_provenance_identity=request.generation_provenance_identity,
        frozen_input_identities=request.frozen_input_identities,
        operational_root_fingerprint=request.operational_root_fingerprint,
        requested_inventory=request.requested_inventory,
    )
    changed_evidence = issue_runtime_authority(changed_request)

    assert changed_request.request_identity != request.request_identity
    assert changed_evidence.request_identity != evidence.request_identity
    assert changed_evidence.issued_payload_identity != evidence.issued_payload_identity
    assert changed_evidence.evidence_identity != evidence.evidence_identity


def test_evidence_from_different_execution_request_cannot_verify() -> None:
    request = _request()

    changed_request = build_runtime_authority_request(
        source_id=request.source_id,
        execution_identity=_identity("changed-execution"),
        scientific_run_identity=request.scientific_run_identity,
        implementation_identity=request.implementation_identity,
        package_instance_identity=request.package_instance_identity,
        generation_provenance_identity=request.generation_provenance_identity,
        frozen_input_identities=request.frozen_input_identities,
        operational_root_fingerprint=request.operational_root_fingerprint,
        requested_inventory=request.requested_inventory,
    )

    foreign_evidence = issue_runtime_authority(changed_request)

    with pytest.raises(ValueError, match="runtime authority evidence mismatch"):
        verify_runtime_authority_evidence(request, foreign_evidence)


@pytest.mark.parametrize(
    ("field_name", "replacement"),
    (
        ("scientific_run_identity", _identity("changed-scientific-run")),
        ("implementation_identity", _identity("changed-implementation")),
        ("package_instance_identity", _identity("changed-package-instance")),
        (
            "generation_provenance_identity",
            _identity("changed-generation-provenance"),
        ),
        ("frozen_input_identities", (_identity("changed-input"),)),
    ),
)
def test_changed_request_provenance_changes_request_identity(
    field_name: str,
    replacement: object,
) -> None:
    request = _request()

    with pytest.raises(ValueError, match="request_identity mismatch"):
        replace(
            request,
            **{field_name: replacement},
            request_identity=request.request_identity,
        )


def test_forged_evidence_identity_cannot_issue_authority() -> None:
    request = _request()
    evidence = issue_runtime_authority(request)

    forged = replace(
        evidence,
        evidence_identity=_identity("forged-evidence"),
    )

    with pytest.raises(ValueError, match="runtime authority evidence mismatch"):
        verify_runtime_authority_evidence(request, forged)


def test_authority_identity_changes_with_execution_chain() -> None:
    request = _request()
    authority = build_runtime_observation_authority(request)

    changed_request = build_runtime_authority_request(
        source_id=request.source_id,
        execution_identity=_identity("changed-execution"),
        scientific_run_identity=request.scientific_run_identity,
        implementation_identity=request.implementation_identity,
        package_instance_identity=request.package_instance_identity,
        generation_provenance_identity=request.generation_provenance_identity,
        frozen_input_identities=request.frozen_input_identities,
        operational_root_fingerprint=request.operational_root_fingerprint,
        requested_inventory=request.requested_inventory,
    )
    changed_authority = build_runtime_observation_authority(changed_request)

    assert changed_authority.execution_identity != authority.execution_identity
    assert (
        changed_authority.issuer_evidence_identity
        != authority.issuer_evidence_identity
    )
    assert changed_authority.authority_identity != authority.authority_identity
