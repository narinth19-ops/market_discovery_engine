from __future__ import annotations

from dataclasses import FrozenInstanceError, fields, is_dataclass, replace
import hashlib
import importlib
import inspect

import pytest

from src.research.temporal_stability.runtime_observations import (
    RuntimeObservationAuthority,
)
from src.research.temporal_stability.source_contract_domain import (
    RuntimeEntryOrdering,
    RuntimeInventorySource,
    RuntimeObservationRole,
)
from src.research.temporal_stability.source_contract_registry import (
    get_future_package_contract_authority,
)


ISSUANCE_PUBLIC_API = (
    "RuntimeAuthorityEvidence",
    "RuntimeAuthorityRequest",
    "build_runtime_authority_request",
    "build_runtime_observation_authority",
    "issue_runtime_authority",
    "verify_runtime_authority_evidence",
)

REGISTRY_PUBLIC_API = (
    "RuntimeAuthorityIssuerContract",
    "RuntimePackageContractAuthority",
    "get_baseline_rerun_package_contract_authority",
    "get_runtime_authority_issuer_contract",
)

REQUEST_FIELDS = (
    "source_id",
    "execution_identity",
    "scientific_run_identity",
    "implementation_identity",
    "package_instance_identity",
    "generation_provenance_identity",
    "frozen_input_identities",
    "operational_root_fingerprint",
    "requested_inventory",
    "request_identity",
)

ISSUER_FIELDS = (
    "authority_kind",
    "schema_version",
    "issuer_contract_version",
    "supported_source_ids",
    "supported_authority_contract_versions",
    "request_projection_version",
    "evidence_projection_version",
    "authority_projection_version",
    "issuer_identity",
)

EVIDENCE_FIELDS = (
    "issuer_identity",
    "issuer_contract_version",
    "source_id",
    "request_identity",
    "issued_payload_identity",
    "authority_contract_version",
    "runtime_contract_version",
    "package_contract_identity",
    "package_contract_version",
    "inventory_authority_identity",
    "evidence_identity",
)

PACKAGE_AUTHORITY_FIELDS = (
    "authority_kind",
    "contract_version",
    "source_ids",
    "roles",
    "inventory_source",
    "entry_ordering",
    "package_contract_identity",
)

ISSUED_AUTHORITY_FIELDS = (
    "authority_contract_version",
    "source_id",
    "issuer_identity",
    "issuer_contract_version",
    "issuer_evidence_identity",
    "issued_payload_identity",
    "execution_identity",
    "scientific_run_identity",
    "implementation_identity",
    "package_instance_identity",
    "generation_provenance_identity",
    "frozen_input_identities",
    "operational_root_fingerprint",
    "package_contract_identity",
    "package_contract_version",
    "expected_inventory",
    "entry_ordering",
    "authenticated",
    "authority_identity",
)


def _identity(label: str) -> str:
    return "sha256:" + hashlib.sha256(label.encode("utf-8")).hexdigest()


def _issuance_module():
    return importlib.import_module(
        "src.research.temporal_stability.runtime_observation_authority"
    )


def _registry_module():
    return importlib.import_module(
        "src.research.temporal_stability.runtime_authority_registry"
    )


def _request(source_id: str = "S08"):
    module = _issuance_module()
    return module.build_runtime_authority_request(
        source_id=source_id,
        execution_identity=_identity("execution"),
        scientific_run_identity=_identity("scientific-run"),
        implementation_identity=_identity("implementation"),
        package_instance_identity=_identity("package-instance"),
        generation_provenance_identity=_identity("generation"),
        frozen_input_identities=(_identity("input"),),
        operational_root_fingerprint="opaque-root-fingerprint",
        requested_inventory=("a.txt",),
    )


# A. RuntimeAuthorityRequest contract.


def test_runtime_authority_issuance_public_api_is_exact() -> None:
    module = _issuance_module()
    assert module.__all__ == ISSUANCE_PUBLIC_API


def test_runtime_authority_request_is_exact_frozen_carrier() -> None:
    module = _issuance_module()
    carrier = module.RuntimeAuthorityRequest
    assert is_dataclass(carrier)
    assert carrier.__dataclass_params__.frozen is True
    assert tuple(field.name for field in fields(carrier)) == REQUEST_FIELDS
    request = _request()
    with pytest.raises(FrozenInstanceError):
        request.source_id = "S09"


def test_runtime_authority_request_identity_is_deterministic_and_sensitive() -> None:
    first = _request()
    second = _request()
    changed = _request("S09")
    assert first == second
    assert first.request_identity == second.request_identity
    assert first.request_identity != changed.request_identity


def test_request_builder_rejects_issuer_owned_fields() -> None:
    signature = inspect.signature(_issuance_module().build_runtime_authority_request)
    for forbidden in (
        "issuer_identity",
        "issuer_contract_version",
        "package_contract_identity",
        "package_contract_version",
        "entry_ordering",
        "authenticated",
        "authority_identity",
    ):
        assert forbidden not in signature.parameters


# B. RuntimeAuthorityIssuerContract trust root.


def test_runtime_authority_registry_public_api_is_exact() -> None:
    module = _registry_module()
    assert module.__all__ == REGISTRY_PUBLIC_API


def test_runtime_authority_issuer_contract_is_exact_frozen_trust_root() -> None:
    module = _registry_module()
    carrier = module.RuntimeAuthorityIssuerContract
    issuer = module.get_runtime_authority_issuer_contract()
    assert is_dataclass(carrier)
    assert carrier.__dataclass_params__.frozen is True
    assert tuple(field.name for field in fields(carrier)) == ISSUER_FIELDS
    assert type(issuer) is carrier
    with pytest.raises(FrozenInstanceError):
        issuer.issuer_contract_version = 2


def test_runtime_issuer_supports_only_runtime_source_inventory() -> None:
    issuer = _registry_module().get_runtime_authority_issuer_contract()
    assert issuer.supported_source_ids == ("S08", "S09", "S21")
    assert issuer.supported_authority_contract_versions == (1,)
    assert issuer.authority_projection_version == 2


@pytest.mark.parametrize("invalid", ("", "0" * 64, "sha256:" + "A" * 64))
def test_runtime_issuer_identity_must_be_canonical(invalid: str) -> None:
    module = _registry_module()
    issuer = module.get_runtime_authority_issuer_contract()
    with pytest.raises(ValueError):
        replace(issuer, issuer_identity=invalid)


# C. RuntimeAuthorityEvidence contract.


def test_runtime_authority_evidence_is_exact_frozen_carrier() -> None:
    module = _issuance_module()
    carrier = module.RuntimeAuthorityEvidence
    evidence = module.issue_runtime_authority(_request())
    assert is_dataclass(carrier)
    assert carrier.__dataclass_params__.frozen is True
    assert tuple(field.name for field in fields(carrier)) == EVIDENCE_FIELDS
    assert type(evidence) is carrier


def test_runtime_authority_evidence_identity_is_deterministic() -> None:
    module = _issuance_module()
    first = module.issue_runtime_authority(_request())
    second = module.issue_runtime_authority(_request())
    assert first == second
    assert first.evidence_identity == second.evidence_identity
    assert first.issued_payload_identity == second.issued_payload_identity


def test_runtime_evidence_rejects_changed_request_binding() -> None:
    module = _issuance_module()
    request = _request()
    evidence = module.issue_runtime_authority(request)
    changed_request = _request("S09")
    with pytest.raises(ValueError):
        module.verify_runtime_authority_evidence(changed_request, evidence)


def test_runtime_evidence_rejects_changed_payload_identity() -> None:
    module = _issuance_module()
    request = _request()
    evidence = module.issue_runtime_authority(request)
    forged = replace(evidence, issued_payload_identity=_identity("forged-payload"))
    with pytest.raises(ValueError):
        module.verify_runtime_authority_evidence(request, forged)


# D. Issued-only RuntimeObservationAuthority verification.


def test_runtime_observation_authority_has_exact_issued_field_inventory() -> None:
    assert tuple(field.name for field in fields(RuntimeObservationAuthority)) == (
        ISSUED_AUTHORITY_FIELDS
    )


def test_runtime_observation_authority_rejects_legacy_direct_construction() -> None:
    with pytest.raises((TypeError, ValueError)):
        RuntimeObservationAuthority(
            authority_contract_version=1,
            execution_identity=_identity("execution"),
            scientific_run_identity=_identity("run"),
            implementation_identity=_identity("implementation"),
            package_instance_identity=_identity("package"),
            generation_provenance_identity=_identity("generation"),
            frozen_input_identities=(_identity("input"),),
            operational_root_fingerprint="root",
            package_contract_identity=_identity("caller-package"),
            package_contract_version=1,
            expected_inventory=("a.txt",),
            entry_ordering=RuntimeEntryOrdering.UTF8_RELATIVE_PATH,
            authenticated=True,
        )


def test_runtime_verifier_rejects_fabricated_issuer_identity() -> None:
    module = _issuance_module()
    request = _request()
    evidence = module.issue_runtime_authority(request)
    forged = replace(evidence, issuer_identity=_identity("unregistered-issuer"))
    with pytest.raises(ValueError):
        module.verify_runtime_authority_evidence(request, forged)


def test_runtime_verifier_rejects_fabricated_package_authority() -> None:
    module = _issuance_module()
    request = _request()
    evidence = module.issue_runtime_authority(request)
    forged = replace(
        evidence,
        package_contract_identity=_identity("unregistered-package-authority"),
    )
    with pytest.raises(ValueError):
        module.verify_runtime_authority_evidence(request, forged)


def test_authenticated_true_without_verified_evidence_cannot_issue_authority() -> None:
    signature = inspect.signature(
        _issuance_module().build_runtime_observation_authority
    )
    assert tuple(signature.parameters) == ("request",)
    assert "authenticated" not in signature.parameters


# E. RuntimePackageContractAuthority ownership.


def test_runtime_package_contract_authority_is_exact_frozen_carrier() -> None:
    module = _registry_module()
    carrier = module.RuntimePackageContractAuthority
    authority = module.get_baseline_rerun_package_contract_authority()
    assert is_dataclass(carrier)
    assert carrier.__dataclass_params__.frozen is True
    assert tuple(field.name for field in fields(carrier)) == PACKAGE_AUTHORITY_FIELDS
    assert type(authority) is carrier


def test_s08_s09_share_explicit_baseline_rerun_package_authority() -> None:
    authority = _registry_module().get_baseline_rerun_package_contract_authority()
    assert authority.source_ids == ("S08", "S09")
    assert authority.roles == (
        RuntimeObservationRole.BASELINE,
        RuntimeObservationRole.INDEPENDENT_RERUN,
    )
    assert authority.inventory_source is RuntimeInventorySource.AUTHORITY_QUALIFIED_INVOCATION
    assert authority.entry_ordering is RuntimeEntryOrdering.UTF8_RELATIVE_PATH


def test_s21_future_package_authority_remains_separate() -> None:
    baseline = _registry_module().get_baseline_rerun_package_contract_authority()
    future = get_future_package_contract_authority()
    assert baseline.package_contract_identity != future.contract_identity
    assert "S21" not in baseline.source_ids
    assert future.source_contract_id == "S13"
