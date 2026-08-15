from __future__ import annotations

from dataclasses import FrozenInstanceError, fields, replace
import importlib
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
    "src.research.temporal_stability."
    "primitive_execution_evidence_artifact"
)
PUBLIC_API = (
    "PrimitiveExecutionEvidenceArtifact",
    "export_execution_evidence",
    "verify_execution_evidence_artifact",
)
FIELDS = (
    "artifact_version",
    "package_identity",
    "canonical_payload",
    "artifact_identity",
)
TOP_LEVEL_KEYS = (
    "artifact_version",
    "audit",
    "package_identity",
    "result",
    "trace",
)
RESULT_KEYS = (
    "contract_identity",
    "dispatch_identity",
    "output",
    "primitive_id",
    "registry_authority_identity",
    "registry_version",
)
AUDIT_KEYS = (
    "contract_identity",
    "dispatch_identity",
    "input_validation_completed",
    "output_validation_completed",
    "primitive_id",
    "registry_authority_identity",
)
TRACE_KEYS = (
    "audit_identity",
    "contract_identity",
    "dispatch_identity",
    "implementation_identity",
    "input_identity",
    "output_identity",
    "primitive_id",
    "result_identity",
    "trace_identity",
    "validation_stage_sequence",
)
IDENTITIES = tuple("sha256:" + str(value) * 64 for value in range(1, 8))


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(f"A7.10 evidence artifact boundary is missing: {error}")


def _package() -> PrimitiveExecutionEvidencePackage:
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
    return PrimitiveExecutionEvidencePackage(
        result=result,
        audit=audit,
        trace=trace,
        package_identity=get_execution_package_identity(
            result=result,
            audit=audit,
            trace=trace,
        ),
    )


def test_public_api_is_exact() -> None:
    assert _module().__all__ == PUBLIC_API


def test_artifact_is_frozen_with_exact_fields() -> None:
    artifact = _module().export_execution_evidence(_package())

    assert tuple(field.name for field in fields(artifact)) == FIELDS
    with pytest.raises(FrozenInstanceError):
        artifact.artifact_version = 2


def test_export_is_explicit_and_separate_from_package() -> None:
    module = _module()
    package = _package()

    artifact = module.export_execution_evidence(package)

    assert artifact.package_identity == package.package_identity
    assert artifact is not package
    assert not hasattr(artifact, "package")


def test_canonical_payload_has_exact_schema_inventory() -> None:
    artifact = _module().export_execution_evidence(_package())
    payload = json.loads(artifact.canonical_payload)

    assert tuple(sorted(payload)) == TOP_LEVEL_KEYS
    assert tuple(sorted(payload["result"])) == RESULT_KEYS
    assert tuple(sorted(payload["audit"])) == AUDIT_KEYS
    assert tuple(sorted(payload["trace"])) == TRACE_KEYS
    assert payload["artifact_version"] == 1
    assert payload["package_identity"] == artifact.package_identity
    assert payload["result"]["output"] == {
        "execution_type": "IntegerValue",
        "fields": {"value": 5},
    }
    assert payload["trace"]["validation_stage_sequence"] == list(
        EXECUTION_VALIDATION_STAGE_SEQUENCE
    )


def test_export_is_byte_deterministic_across_package_instances() -> None:
    module = _module()

    first = module.export_execution_evidence(_package())
    second = module.export_execution_evidence(_package())

    assert first.canonical_payload == second.canonical_payload
    assert first.artifact_identity == second.artifact_identity
    assert first is not second


@pytest.mark.parametrize(
    "replacement",
    (bytearray(b"{}"), memoryview(b"{}"), "{}"),
)
def test_artifact_rejects_non_exact_bytes(replacement: object) -> None:
    artifact = _module().export_execution_evidence(_package())

    with pytest.raises(TypeError):
        replace(artifact, canonical_payload=replacement)


def test_export_rejects_non_exact_package() -> None:
    with pytest.raises(TypeError):
        _module().export_execution_evidence({})


@pytest.mark.parametrize(
    "mutation",
    (
        lambda payload: b" " + payload,
        lambda payload: payload + b"\n",
        lambda payload: payload.replace(b'"artifact_version":1', b'"artifact_version":2'),
        lambda payload: payload.replace(b'"package_identity"', b'"extra"', 1),
        lambda payload: payload[:-1],
    ),
)
def test_verifier_rejects_noncanonical_or_changed_payload(mutation) -> None:
    module = _module()
    artifact = module.export_execution_evidence(_package())
    changed = mutation(artifact.canonical_payload)

    with pytest.raises(ValueError):
        module.verify_execution_evidence_artifact(
            replace(artifact, canonical_payload=changed)
        )


def test_verifier_rejects_correctly_formed_wrong_artifact_identity() -> None:
    module = _module()
    artifact = module.export_execution_evidence(_package())

    with pytest.raises(ValueError):
        module.verify_execution_evidence_artifact(
            replace(artifact, artifact_identity=IDENTITIES[6])
        )


def test_verifier_is_pure_and_does_not_rewrite_bytes() -> None:
    module = _module()
    artifact = module.export_execution_evidence(_package())
    original = (
        artifact,
        artifact.artifact_version,
        artifact.package_identity,
        artifact.canonical_payload,
        artifact.artifact_identity,
    )

    verified = module.verify_execution_evidence_artifact(artifact)

    assert verified is artifact
    assert original == (
        artifact,
        artifact.artifact_version,
        artifact.package_identity,
        artifact.canonical_payload,
        artifact.artifact_identity,
    )
