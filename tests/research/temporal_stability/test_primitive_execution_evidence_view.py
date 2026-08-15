from __future__ import annotations

from dataclasses import FrozenInstanceError, fields
import importlib
import inspect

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
    export_execution_evidence,
)
from src.research.temporal_stability.primitive_execution_evidence_verifier import (
    PrimitiveExecutionEvidenceVerification,
    verify_execution_evidence,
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
    "src.research.temporal_stability.primitive_execution_evidence_view"
)
PUBLIC_API = (
    "PrimitiveExecutionEvidenceView",
    "consume_verified_execution_evidence",
)
FIELDS = (
    "artifact_version",
    "primitive_id",
    "artifact_identity",
    "package_identity",
    "result_identity",
    "audit_identity",
    "trace_identity",
    "verification_identity",
    "registry_authority_identity",
    "contract_identity",
    "dispatch_identity",
    "implementation_identity",
    "input_identity",
    "output_identity",
    "validation_stage_sequence",
    "view_identity",
)
IDENTITIES = tuple("sha256:" + str(value) * 64 for value in range(1, 9))


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(f"A7.12 verified evidence view is missing: {error}")


def _artifact(
    *,
    output_value: int = 5,
    input_identity: str = IDENTITIES[4],
) -> PrimitiveExecutionEvidenceArtifact:
    registry, dispatch, contract, implementation = IDENTITIES[:4]
    result = PrimitiveExecutionResult(
        primitive_id=PrimitiveId.INTEGER_ADD,
        output=IntegerValue(output_value),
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
        "input_identity": input_identity,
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


def _consume(
    artifact: PrimitiveExecutionEvidenceArtifact | None = None,
    verification: PrimitiveExecutionEvidenceVerification | None = None,
):
    module = _module()
    selected_artifact = artifact or _artifact()
    selected_verification = verification or verify_execution_evidence(
        selected_artifact
    )
    return module.consume_verified_execution_evidence(
        selected_artifact,
        selected_verification,
    )


def test_public_api_is_exact() -> None:
    assert _module().__all__ == PUBLIC_API


def test_view_is_frozen_with_exact_fields() -> None:
    view = _consume()

    assert tuple(field.name for field in fields(view)) == FIELDS
    with pytest.raises(FrozenInstanceError):
        view.artifact_version = 2


def test_valid_artifact_and_matching_receipt_produce_view() -> None:
    module = _module()
    artifact = _artifact()
    receipt = verify_execution_evidence(artifact)

    view = module.consume_verified_execution_evidence(artifact, receipt)

    assert type(view) is module.PrimitiveExecutionEvidenceView
    assert view.artifact_identity == artifact.artifact_identity
    assert view.verification_identity == receipt.verification_identity


@pytest.mark.parametrize(
    "artifact,verification",
    (
        (object(), None),
        (None, object()),
    ),
)
def test_consumption_requires_exact_boundary_types(
    artifact: object | None,
    verification: object | None,
) -> None:
    module = _module()
    valid_artifact = _artifact()
    valid_receipt = verify_execution_evidence(valid_artifact)

    with pytest.raises(TypeError):
        module.consume_verified_execution_evidence(
            valid_artifact if artifact is None else artifact,
            valid_receipt if verification is None else verification,
        )


def test_receipt_from_another_valid_artifact_is_rejected() -> None:
    artifact = _artifact(output_value=5)
    other = _artifact(output_value=6)

    with pytest.raises(ValueError):
        _consume(artifact, verify_execution_evidence(other))


def test_structurally_valid_forged_receipt_is_rejected() -> None:
    module = _module()
    artifact = _artifact()
    receipt = verify_execution_evidence(artifact)
    facts = {
        "artifact_version": receipt.artifact_version,
        "artifact_identity": IDENTITIES[7],
        "package_identity": receipt.package_identity,
        "result_identity": receipt.result_identity,
        "audit_identity": receipt.audit_identity,
        "trace_identity": receipt.trace_identity,
    }
    forged = PrimitiveExecutionEvidenceVerification(
        **facts,
        verification_identity=(
            __import__(
                "src.research.temporal_stability."
                "primitive_execution_evidence_verifier",
                fromlist=["_verification_identity"],
            )._verification_identity(**facts)
        ),
    )

    with pytest.raises(ValueError):
        module.consume_verified_execution_evidence(artifact, forged)


def test_view_exposes_verified_metadata_projection() -> None:
    view = _consume()

    assert view.primitive_id is PrimitiveId.INTEGER_ADD
    assert view.registry_authority_identity == IDENTITIES[0]
    assert view.dispatch_identity == IDENTITIES[1]
    assert view.contract_identity == IDENTITIES[2]
    assert view.implementation_identity == IDENTITIES[3]
    assert view.input_identity == IDENTITIES[4]
    assert view.validation_stage_sequence == EXECUTION_VALIDATION_STAGE_SEQUENCE


def test_view_contains_no_raw_or_upstream_carriers() -> None:
    view = _consume()

    assert not hasattr(view, "artifact")
    assert not hasattr(view, "verification")
    assert not hasattr(view, "canonical_payload")
    assert not hasattr(view, "result")
    assert not hasattr(view, "audit")
    assert not hasattr(view, "trace")
    assert not hasattr(view, "package")
    assert not hasattr(view, "output")
    assert all(
        not isinstance(
            getattr(view, field.name),
            (dict, list, set, bytearray, memoryview),
        )
        for field in fields(view)
    )


def test_validation_stage_sequence_is_exact_immutable_tuple() -> None:
    view = _consume()

    assert type(view.validation_stage_sequence) is tuple
    assert view.validation_stage_sequence == EXECUTION_VALIDATION_STAGE_SEQUENCE


def test_same_verified_facts_produce_same_view_identity() -> None:
    first = _consume(_artifact())
    second = _consume(_artifact())

    assert first is not second
    assert first.view_identity == second.view_identity


@pytest.mark.parametrize(
    "first,second",
    (
        (_artifact(output_value=5), _artifact(output_value=6)),
        (
            _artifact(input_identity=IDENTITIES[4]),
            _artifact(input_identity=IDENTITIES[5]),
        ),
    ),
)
def test_changed_verified_metadata_changes_view_identity(
    first: PrimitiveExecutionEvidenceArtifact,
    second: PrimitiveExecutionEvidenceArtifact,
) -> None:
    assert _consume(first).view_identity != _consume(second).view_identity


def test_view_rejects_incorrect_view_identity() -> None:
    module = _module()
    view = _consume()
    values = {field.name: getattr(view, field.name) for field in fields(view)}
    values["view_identity"] = IDENTITIES[7]

    with pytest.raises(ValueError):
        module.PrimitiveExecutionEvidenceView(**values)


def test_consumption_does_not_mutate_artifact_or_receipt() -> None:
    artifact = _artifact()
    receipt = verify_execution_evidence(artifact)
    artifact_before = tuple(getattr(artifact, field.name) for field in fields(artifact))
    receipt_before = tuple(getattr(receipt, field.name) for field in fields(receipt))

    _consume(artifact, receipt)

    assert tuple(getattr(artifact, field.name) for field in fields(artifact)) == artifact_before
    assert tuple(getattr(receipt, field.name) for field in fields(receipt)) == receipt_before


def test_view_constructor_rejects_mutable_stage_sequence() -> None:
    module = _module()
    view = _consume()
    values = {field.name: getattr(view, field.name) for field in fields(view)}
    values["validation_stage_sequence"] = list(EXECUTION_VALIDATION_STAGE_SEQUENCE)

    with pytest.raises(TypeError):
        module.PrimitiveExecutionEvidenceView(**values)


def test_consumption_boundary_has_no_reconstruction_or_side_effects() -> None:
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
        "PrimitiveExecutionResult(",
        "PrimitiveExecutionAudit(",
        "PrimitiveExecutionTrace(",
        "PrimitiveExecutionEvidencePackage(",
        "IntegerValue(",
    )

    assert all(token not in source for token in forbidden)
