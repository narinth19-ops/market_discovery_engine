from __future__ import annotations

import hashlib
import importlib
import inspect
import json

import pytest

from src.research.temporal_stability.execution_values import IntegerValue
from src.research.temporal_stability.primitive_contract_domain import PrimitiveId
from src.research.temporal_stability.primitive_execution_audit import (
    PrimitiveExecutionAudit,
)
from src.research.temporal_stability.primitive_execution_evidence import (
    PrimitiveExecutionEvidencePackage,
)

from src.research.temporal_stability.primitive_execution_package_identity import (
    get_execution_package_identity,
)
from src.research.temporal_stability.primitive_execution_evidence_artifact import (
    PrimitiveExecutionEvidenceArtifact,
    _artifact_identity,
    export_execution_evidence,
    verify_execution_evidence_artifact,
)
from src.research.temporal_stability.primitive_execution_result import (
    PrimitiveExecutionResult,
)
from src.research.temporal_stability.primitive_execution_identity import (
    get_execution_carrier_identity,
    get_execution_output_identity,
    get_execution_trace_identity,
)
from src.research.temporal_stability.primitive_execution_trace import (
    PrimitiveExecutionTrace,
    EXECUTION_VALIDATION_STAGE_SEQUENCE,
)


MODULE = (
    "src.research.temporal_stability.primitive_execution_evidence_ingress"
)
PUBLIC_API = ("import_execution_evidence_artifact",)
IDENTITIES = tuple("sha256:" + str(value) * 64 for value in range(1, 9))


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(f"A7.13 evidence artifact ingress is missing: {error}")


def _artifact() -> PrimitiveExecutionEvidenceArtifact:
    registry, dispatch, contract, implementation = IDENTITIES[:4]
    result = PrimitiveExecutionResult(
        primitive_id=PrimitiveId.INTEGER_ADD,
        output=IntegerValue(5),
        registry_version=1,
        registry_authority_identity=registry,
        dispatch_identity=dispatch,
        contract_identity=contract,
    )
    audit = PrimitiveExecutionAudit(
        primitive_id=PrimitiveId.INTEGER_ADD,
        registry_authority_identity=registry,
        dispatch_identity=dispatch,
        contract_identity=contract,
        input_validation_completed=True,
        output_validation_completed=True,
    )
    trace_facts = {
        "primitive_id": PrimitiveId.INTEGER_ADD,
        "input_identity": IDENTITIES[4],
        "output_identity": get_execution_output_identity(
            PrimitiveId.INTEGER_ADD,
            result.output,
        ),
        "contract_identity": contract,
        "dispatch_identity": dispatch,
        "implementation_identity": implementation,
        "result_identity": get_execution_carrier_identity(result),
        "audit_identity": get_execution_carrier_identity(audit),
        "validation_stage_sequence": EXECUTION_VALIDATION_STAGE_SEQUENCE,
    }
    trace = PrimitiveExecutionTrace(
        **trace_facts,
        trace_identity=get_execution_trace_identity(**trace_facts),
    )
    package = PrimitiveExecutionEvidencePackage(
        result=result,
        audit=audit,
        trace=trace,
        package_identity=get_execution_package_identity(
            result=result,
            audit=audit,
            trace=trace,
        ),
    )
    return export_execution_evidence(package)


def _canonical_bytes(value: object) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _identity_for(payload: bytes, package_identity: str) -> str:
    return _artifact_identity(
        artifact_version=1,
        package_identity=package_identity,
        canonical_payload=payload,
    )


def test_public_api_is_exact() -> None:
    assert _module().__all__ == PUBLIC_API


def test_valid_external_bytes_import_exact_artifact() -> None:
    source = _artifact()
    imported = _module().import_execution_evidence_artifact(
        source.canonical_payload,
        source.artifact_identity,
    )

    assert type(imported) is PrimitiveExecutionEvidenceArtifact
    assert imported == source
    assert imported is not source


def test_export_ingress_artifact_verification_composition_preserves_bytes() -> None:
    exported = _artifact()
    imported = _module().import_execution_evidence_artifact(
        exported.canonical_payload,
        exported.artifact_identity,
    )

    assert imported.canonical_payload == exported.canonical_payload
    assert verify_execution_evidence_artifact(imported) is imported


@pytest.mark.parametrize(
    "payload",
    (
        "{}",
        bytearray(b"{}"),
        memoryview(b"{}"),
    ),
)
def test_payload_requires_exact_bytes(payload: object) -> None:
    with pytest.raises(TypeError):
        _module().import_execution_evidence_artifact(
            payload,
            IDENTITIES[0],
        )


@pytest.mark.parametrize("identity", (b"sha256:bad", 1, None))
def test_expected_identity_requires_exact_string(identity: object) -> None:
    with pytest.raises(TypeError):
        _module().import_execution_evidence_artifact(b"{}", identity)


@pytest.mark.parametrize(
    "identity",
    (
        "",
        "sha256:bad",
        "sha256:" + "A" * 64,
        "0" * 64,
    ),
)
def test_expected_identity_requires_prefixed_lowercase_sha256(
    identity: str,
) -> None:
    with pytest.raises(ValueError):
        _module().import_execution_evidence_artifact(b"{}", identity)


def test_wrong_expected_artifact_identity_is_rejected() -> None:
    artifact = _artifact()

    with pytest.raises(ValueError):
        _module().import_execution_evidence_artifact(
            artifact.canonical_payload,
            IDENTITIES[7],
        )


def test_altered_payload_with_original_identity_is_rejected() -> None:
    artifact = _artifact()
    payload = json.loads(artifact.canonical_payload)
    payload["result"]["output"]["fields"]["value"] = 6

    with pytest.raises(ValueError):
        _module().import_execution_evidence_artifact(
            _canonical_bytes(payload),
            artifact.artifact_identity,
        )


def test_noncanonical_bytes_are_not_normalized_even_with_matching_identity() -> None:
    artifact = _artifact()
    value = json.loads(artifact.canonical_payload)
    noncanonical = json.dumps(value, indent=2).encode("utf-8")
    identity = _identity_for(noncanonical, artifact.package_identity)

    with pytest.raises(ValueError):
        _module().import_execution_evidence_artifact(
            noncanonical,
            identity,
        )


@pytest.mark.parametrize(
    "payload",
    (
        b"\xff",
        b"{",
        b"[]",
    ),
)
def test_invalid_representation_is_rejected(payload: bytes) -> None:
    with pytest.raises(ValueError):
        _module().import_execution_evidence_artifact(
            payload,
            IDENTITIES[0],
        )


def test_duplicate_json_keys_are_rejected() -> None:
    payload = b'{"artifact_version":1,"artifact_version":1}'

    with pytest.raises(ValueError):
        _module().import_execution_evidence_artifact(
            payload,
            IDENTITIES[0],
        )


@pytest.mark.parametrize("mutation", ("missing", "extra"))
def test_top_level_schema_inventory_is_exact(mutation: str) -> None:
    artifact = _artifact()
    payload = json.loads(artifact.canonical_payload)
    if mutation == "missing":
        del payload["audit"]
    else:
        payload["extension"] = True
    canonical = _canonical_bytes(payload)
    identity = _identity_for(canonical, artifact.package_identity)

    with pytest.raises(ValueError):
        _module().import_execution_evidence_artifact(canonical, identity)


def test_unsupported_artifact_version_is_rejected() -> None:
    artifact = _artifact()
    payload = json.loads(artifact.canonical_payload)
    payload["artifact_version"] = 2
    canonical = _canonical_bytes(payload)
    identity = _identity_for(canonical, artifact.package_identity)

    with pytest.raises(ValueError):
        _module().import_execution_evidence_artifact(canonical, identity)


def test_malformed_embedded_package_identity_is_rejected() -> None:
    artifact = _artifact()
    payload = json.loads(artifact.canonical_payload)
    payload["package_identity"] = "sha256:bad"
    canonical = _canonical_bytes(payload)
    digest = "sha256:" + hashlib.sha256(canonical).hexdigest()

    with pytest.raises(ValueError):
        _module().import_execution_evidence_artifact(canonical, digest)


def test_same_inputs_produce_equivalent_distinct_artifacts() -> None:
    source = _artifact()
    first = _module().import_execution_evidence_artifact(
        source.canonical_payload,
        source.artifact_identity,
    )
    second = _module().import_execution_evidence_artifact(
        source.canonical_payload,
        source.artifact_identity,
    )

    assert first == second
    assert first is not second


def test_ingress_does_not_mutate_inputs() -> None:
    source = _artifact()
    payload_before = bytes(source.canonical_payload)
    identity_before = str(source.artifact_identity)

    _module().import_execution_evidence_artifact(
        source.canonical_payload,
        source.artifact_identity,
    )

    assert source.canonical_payload == payload_before
    assert source.artifact_identity == identity_before


def test_ingress_has_no_reconstruction_or_side_effects() -> None:
    source = inspect.getsource(_module())
    forbidden = (
        "open(",
        "socket",
        "requests",
        "logging",
        "datetime",
        "time.time",
        "os.environ",
        "execute_primitive",
        "build_runtime_dispatch_registry",
        "get_primitive_contract_registry",
        "PrimitiveExecutionEvidencePackage(",
        "PrimitiveExecutionResult(",
        "PrimitiveExecutionAudit(",
        "PrimitiveExecutionTrace(",
        "IntegerValue(",
        "verify_execution_evidence(",
        "consume_verified_execution_evidence(",
    )

    assert all(token not in source for token in forbidden)
