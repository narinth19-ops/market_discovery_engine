from __future__ import annotations

from dataclasses import FrozenInstanceError, fields
from pathlib import Path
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
    "src.research.temporal_stability."
    "primitive_execution_evidence_verifier"
)
PUBLIC_API = (
    "PrimitiveExecutionEvidenceVerification",
    "verify_execution_evidence",
)
FIELDS = (
    "artifact_version",
    "artifact_identity",
    "package_identity",
    "result_identity",
    "audit_identity",
    "trace_identity",
    "verification_identity",
)
IDENTITIES = tuple("sha256:" + str(value) * 64 for value in range(1, 9))


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(f"A7.11 independent evidence verifier is missing: {error}")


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
    facts = {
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
        **facts,
        trace_identity=get_execution_trace_identity(**facts),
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


def _canonical_bytes(payload: dict[str, object]) -> bytes:
    return json.dumps(
        payload,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _envelope_valid_mutation(case: str) -> PrimitiveExecutionEvidenceArtifact:
    artifact = _artifact()
    payload = json.loads(artifact.canonical_payload)
    package_identity = artifact.package_identity
    if case == "primitive":
        payload["result"]["primitive_id"] = "LOAD_RAW_BYTES"
    elif case == "contract":
        payload["audit"]["contract_identity"] = IDENTITIES[7]
    elif case == "dispatch":
        payload["audit"]["dispatch_identity"] = IDENTITIES[7]
    elif case == "registry":
        payload["audit"]["registry_authority_identity"] = IDENTITIES[7]
    elif case == "result":
        payload["trace"]["result_identity"] = IDENTITIES[7]
    elif case == "audit":
        payload["trace"]["audit_identity"] = IDENTITIES[7]
    elif case == "output":
        payload["result"]["output"]["fields"]["value"] = 6
    elif case == "stages":
        payload["trace"]["validation_stage_sequence"] = list(
            reversed(EXECUTION_VALIDATION_STAGE_SEQUENCE)
        )
    elif case == "trace":
        payload["trace"]["trace_identity"] = IDENTITIES[7]
    elif case == "package":
        package_identity = IDENTITIES[7]
        payload["package_identity"] = package_identity
    else:
        raise KeyError(case)
    canonical_payload = _canonical_bytes(payload)
    identity = _artifact_identity(
        artifact_version=1,
        package_identity=package_identity,
        canonical_payload=canonical_payload,
    )
    mutated = PrimitiveExecutionEvidenceArtifact(
        artifact_version=1,
        package_identity=package_identity,
        canonical_payload=canonical_payload,
        artifact_identity=identity,
    )
    assert verify_execution_evidence_artifact(mutated) is mutated
    return mutated


def _receipt(**changes: object):
    module = _module()
    values = {
        "artifact_version": 1,
        "artifact_identity": IDENTITIES[0],
        "package_identity": IDENTITIES[1],
        "result_identity": IDENTITIES[2],
        "audit_identity": IDENTITIES[3],
        "trace_identity": IDENTITIES[4],
    }
    identity = module._verification_identity(**values)
    values.update(changes)
    values["verification_identity"] = changes.get(
        "verification_identity",
        identity,
    )
    return module.PrimitiveExecutionEvidenceVerification(**values)


def test_public_api_is_exact() -> None:
    assert _module().__all__ == PUBLIC_API


def test_verification_is_frozen_with_exact_fields() -> None:
    verification = _receipt()

    assert tuple(field.name for field in fields(verification)) == FIELDS
    with pytest.raises(FrozenInstanceError):
        verification.artifact_version = 2


@pytest.mark.parametrize(
    "changes,error_type",
    (
        ({"artifact_version": True}, ValueError),
        ({"artifact_identity": "sha256:bad"}, ValueError),
        ({"package_identity": ""}, ValueError),
        ({"result_identity": 1}, ValueError),
        ({"verification_identity": IDENTITIES[7]}, ValueError),
    ),
)
def test_verification_rejects_invalid_receipt_values(
    changes: dict[str, object],
    error_type: type[Exception],
) -> None:
    with pytest.raises(error_type):
        _receipt(**changes)


def test_execution_evidence_components_use_public_identity_boundary() -> None:
    artifact = _artifact()
    payload = json.loads(artifact.canonical_payload)

    result = PrimitiveExecutionResult(
        primitive_id=PrimitiveId.INTEGER_ADD,
        output=IntegerValue(5),
        registry_version=1,
        registry_authority_identity=IDENTITIES[0],
        dispatch_identity=IDENTITIES[1],
        contract_identity=IDENTITIES[2],
    )

    audit = PrimitiveExecutionAudit(
        primitive_id=PrimitiveId.INTEGER_ADD,
        registry_authority_identity=IDENTITIES[0],
        dispatch_identity=IDENTITIES[1],
        contract_identity=IDENTITIES[2],
        input_validation_completed=True,
        output_validation_completed=True,
    )

    module = _module()

    assert payload["result"]["primitive_id"] == result.primitive_id.value
    assert payload["audit"]["primitive_id"] == audit.primitive_id.value
    reconstructed_result = module._reconstruct_result(
        payload["result"]
    )
    reconstructed_audit = module._reconstruct_audit(
        payload["audit"]
    )

    assert reconstructed_result == result
    assert reconstructed_audit == audit
    assert (
        get_execution_carrier_identity(reconstructed_result)
        == get_execution_carrier_identity(result)
    )
    assert (
        get_execution_carrier_identity(reconstructed_audit)
        == get_execution_carrier_identity(audit)
    )


def test_verifier_reconstructs_execution_trace_for_public_identity_boundary() -> None:
    artifact = _artifact()
    payload = json.loads(artifact.canonical_payload)

    module = _module()

    trace = module._reconstruct_trace(
        payload["trace"]
    )

    assert type(trace) is PrimitiveExecutionTrace



def test_verifier_reconstructs_execution_carriers_for_public_identity_boundary() -> None:
    artifact = _artifact()
    payload = json.loads(artifact.canonical_payload)

    module = _module()

    result = module._reconstruct_result(
        payload["result"]
    )

    audit = module._reconstruct_audit(
        payload["audit"]
    )

    assert type(result) is PrimitiveExecutionResult
    assert type(audit) is PrimitiveExecutionAudit



def test_verifier_component_identity_matches_public_identity_boundary() -> None:
    artifact = _artifact()
    payload = json.loads(artifact.canonical_payload)

    module = _module()

    result = module._reconstruct_result(
        payload["result"]
    )
    audit = module._reconstruct_audit(
        payload["audit"]
    )

    assert get_execution_carrier_identity(result)
    assert get_execution_carrier_identity(audit)

    assert get_execution_output_identity(
        result.primitive_id,
        result.output,
    )



def test_verifier_does_not_own_component_identity_hash_implementation() -> None:
    source = Path(
        "src/research/temporal_stability/"
        "primitive_execution_evidence_verifier.py"
    ).read_text()

    assert "def _result_identity(" not in source
    assert "def _audit_identity(" not in source
    assert "def _output_identity(" not in source



def test_valid_artifact_produces_deterministic_identity_only_receipt() -> None:
    module = _module()
    artifact = _artifact()

    first = module.verify_execution_evidence(artifact)
    second = module.verify_execution_evidence(_artifact())

    assert type(first) is module.PrimitiveExecutionEvidenceVerification
    assert first == second
    assert first.verification_identity == second.verification_identity
    assert first.artifact_identity == artifact.artifact_identity
    assert first.package_identity == artifact.package_identity
    assert not hasattr(first, "artifact")
    assert not hasattr(first, "canonical_payload")
    assert not hasattr(first, "result")
    assert not hasattr(first, "audit")
    assert not hasattr(first, "trace")


@pytest.mark.parametrize(
    "case",
    (
        "primitive",
        "contract",
        "dispatch",
        "registry",
        "result",
        "audit",
        "output",
        "stages",
        "trace",
        "package",
    ),
)
def test_envelope_valid_but_chain_invalid_artifact_is_rejected(
    case: str,
) -> None:
    artifact = _envelope_valid_mutation(case)

    with pytest.raises(ValueError):
        _module().verify_execution_evidence(artifact)


def test_verification_is_pure_and_does_not_repair_artifact() -> None:
    module = _module()
    artifact = _artifact()
    original = (
        artifact,
        artifact.canonical_payload,
        artifact.artifact_identity,
        artifact.package_identity,
    )

    module.verify_execution_evidence(artifact)

    assert original == (
        artifact,
        artifact.canonical_payload,
        artifact.artifact_identity,
        artifact.package_identity,
    )


def test_verifier_source_has_no_runtime_or_environment_dependency() -> None:
    source = inspect.getsource(_module())

    for forbidden in (
        "execute_primitive",
        "get_primitive_contract",
        "RuntimeDispatchRegistry",
        "open(",
        "socket",
        "timestamp",
        "environ",
        "logging",
    ):
        assert forbidden not in source
