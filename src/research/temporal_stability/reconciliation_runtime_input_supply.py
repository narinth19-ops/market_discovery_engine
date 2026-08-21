"""Verified source-backed runtime input supply for reconciliation nodes."""

from __future__ import annotations

from dataclasses import InitVar, dataclass
import hashlib
import json
import re

from .attested_reconciliation_execution_plan import (
    AttestedReconciliationExecutionPlan,
    ReconciliationSourceBinding,
    SourceInputBinding,
)
from .physical_dataset_identity import get_physical_dataset_identity
from .physical_schema_validation import ValidatedPhysicalDataset
from .validated_external_attestation import ValidatedExternalAttestation
from .runtime_observations import (
    ValidatedRuntimeObservationPair,
    validate_independent_runtime_observation_pair,
)


__all__ = (
    "VerifiedRuntimeInputSupply",
    "supply_validated_physical_dataset",
    "supply_validated_external_attestation",
    "supply_validated_runtime_observation_pair",
)


_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")
_SUPPLY_TOKEN = object()
_SUPPLY_VERSION = 1
_PHYSICAL_CSV_STATE = "VALIDATED_PHYSICAL_CSV_DATASET"
_PHYSICAL_JSON_STATE = "VALIDATED_PHYSICAL_JSON_DATASET"
_EXTERNAL_ATTESTATION_STATE = "VALIDATED_EXTERNAL_ATTESTATION"
_RUNTIME_OBSERVATION_PAIR_STATE = "VALIDATED_RUNTIME_OBSERVATION_PAIR"


def _identity(projection: dict[str, object]) -> str:
    encoded = json.dumps(
        projection,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def _supply_projection(
    *,
    supply_version: int,
    plan_identity: str,
    reconciliation_id: str,
    consumer_node_id: str,
    input_ordinal: int,
    source_binding_identity: str,
    value_identity: str,
) -> dict[str, object]:
    return {
        "consumer_node_id": consumer_node_id,
        "input_ordinal": input_ordinal,
        "plan_identity": plan_identity,
        "reconciliation_id": reconciliation_id,
        "source_binding_identity": source_binding_identity,
        "supply_version": supply_version,
        "value_identity": value_identity,
    }


def _runtime_pair_value_identity(
    pair: ValidatedRuntimeObservationPair,
) -> str:
    if type(pair) is not ValidatedRuntimeObservationPair:
        raise TypeError(
            "pair must be an exact ValidatedRuntimeObservationPair"
        )

    # Re-run the frozen A1 pair contract. P2a does not create pair authority;
    # it only derives an association identity from already-validated facts.
    validated = validate_independent_runtime_observation_pair(
        pair.baseline,
        pair.independent_rerun,
    )
    if validated != pair:
        raise ValueError("runtime observation pair validation mismatch")

    def observation_projection(observation: object) -> dict[str, object]:
        authority = observation.authority
        return {
            "authority_identity": authority.authority_identity,
            "entries": [
                {
                    "relative_path": entry.relative_path,
                    "byte_count": entry.byte_count,
                    "sha256": entry.sha256,
                }
                for entry in observation.entries
            ],
            "role": observation.role.value,
            "source_id": observation.source_id,
        }

    return _identity(
        {
            "runtime_observation_pair_value_contract_version": 1,
            "baseline": observation_projection(pair.baseline),
            "independent_rerun": observation_projection(
                pair.independent_rerun
            ),
        }
    )


@dataclass(frozen=True)
class VerifiedRuntimeInputSupply:
    supply_version: int
    plan_identity: str
    reconciliation_id: str
    consumer_node_id: str
    input_ordinal: int
    source_binding_identity: str
    value: (
        ValidatedPhysicalDataset
        | ValidatedExternalAttestation
        | ValidatedRuntimeObservationPair
    )
    value_identity: str
    supply_identity: str
    _token: InitVar[object] = None

    def __post_init__(self, _token: object) -> None:
        if _token is not _SUPPLY_TOKEN:
            raise ValueError(
                "VerifiedRuntimeInputSupply must originate from its supply boundary"
            )
        if type(self.supply_version) is not int or self.supply_version <= 0:
            raise ValueError("supply_version must be a positive exact integer")
        for name in ("reconciliation_id", "consumer_node_id"):
            value = getattr(self, name)
            if type(value) is not str or not value:
                raise TypeError(f"{name} must be a nonempty exact string")
        if type(self.input_ordinal) is not int or self.input_ordinal <= 0:
            raise ValueError("input_ordinal must be a positive exact integer")
        for name in (
            "plan_identity",
            "source_binding_identity",
            "value_identity",
            "supply_identity",
        ):
            value = getattr(self, name)
            if type(value) is not str or _IDENTITY.fullmatch(value) is None:
                raise ValueError(f"{name} must be a canonical SHA-256 identity")
        if type(self.value) is ValidatedPhysicalDataset:
            if get_physical_dataset_identity(self.value) != self.value_identity:
                raise ValueError(
                    "value_identity does not match physical dataset"
                )
        elif type(self.value) is ValidatedExternalAttestation:
            if (
                self.value.external_attestation_identity
                != self.value_identity
            ):
                raise ValueError(
                    "value_identity does not match external attestation"
                )
        elif type(self.value) is ValidatedRuntimeObservationPair:
            if (
                _runtime_pair_value_identity(self.value)
                != self.value_identity
            ):
                raise ValueError(
                    "value_identity does not match runtime observation pair"
                )
        else:
            raise TypeError(
                "value must be an exact supported validated source carrier"
            )
        expected = _identity(
            _supply_projection(
                supply_version=self.supply_version,
                plan_identity=self.plan_identity,
                reconciliation_id=self.reconciliation_id,
                consumer_node_id=self.consumer_node_id,
                input_ordinal=self.input_ordinal,
                source_binding_identity=self.source_binding_identity,
                value_identity=self.value_identity,
            )
        )
        if self.supply_identity != expected:
            raise ValueError("supply_identity mismatch")


def _resolve_source_binding(
    plan: AttestedReconciliationExecutionPlan,
    reconciliation_id: str,
    consumer_node_id: str,
    input_ordinal: int,
) -> ReconciliationSourceBinding:
    nodes = tuple(
        node
        for node in plan.nodes
        if node.reconciliation_id == reconciliation_id
        and node.node_id == consumer_node_id
    )
    if len(nodes) != 1:
        raise ValueError("consumer node does not resolve exactly once in plan")
    node = nodes[0]
    if input_ordinal > len(node.ordered_inputs):
        raise ValueError("input ordinal is outside the consumer input inventory")
    input_binding = node.ordered_inputs[input_ordinal - 1]
    if type(input_binding) is not SourceInputBinding:
        raise ValueError("consumer input is not source-backed")

    bindings = tuple(
        binding
        for binding in plan.source_bindings
        if binding.reconciliation_id == reconciliation_id
        and binding.node_id == consumer_node_id
        and binding.input_ordinal == input_ordinal
    )
    if len(bindings) != 1:
        raise ValueError("source binding does not resolve exactly once in plan")
    binding = bindings[0]
    if binding.source_binding_identity != input_binding.source_binding_identity:
        raise ValueError("source input and source authority binding differ")
    return binding


def supply_validated_physical_dataset(
    *,
    plan: AttestedReconciliationExecutionPlan,
    reconciliation_id: str,
    consumer_node_id: str,
    input_ordinal: int,
    dataset: ValidatedPhysicalDataset,
) -> VerifiedRuntimeInputSupply:
    if type(plan) is not AttestedReconciliationExecutionPlan:
        raise TypeError("plan must be an exact AttestedReconciliationExecutionPlan")
    if type(reconciliation_id) is not str or not reconciliation_id:
        raise TypeError("reconciliation_id must be a nonempty exact string")
    if type(consumer_node_id) is not str or not consumer_node_id:
        raise TypeError("consumer_node_id must be a nonempty exact string")
    if type(input_ordinal) is not int or input_ordinal <= 0:
        raise ValueError("input_ordinal must be a positive exact integer")
    if type(dataset) is not ValidatedPhysicalDataset:
        raise TypeError("dataset must be an exact ValidatedPhysicalDataset")

    binding = _resolve_source_binding(
        plan,
        reconciliation_id,
        consumer_node_id,
        input_ordinal,
    )
    expected_formats = {
        _PHYSICAL_CSV_STATE: "CSV",
        _PHYSICAL_JSON_STATE: "JSON",
    }

    expected_format = expected_formats.get(
        binding.expected_state_kind
    )

    if expected_format is None:
        raise ValueError(
            "source binding does not require a supported physical dataset"
        )

    if binding.required_members:
        raise ValueError(
            "physical dataset binding cannot require package members"
        )

    if dataset.source_id != binding.source_contract_id:
        raise ValueError(
            "physical dataset source contract does not match binding"
        )

    if dataset.format != expected_format:
        raise ValueError(
            "physical dataset format does not match binding"
        )

    if not set(binding.required_fields).issubset(dataset.field_names):
        raise ValueError(
            "physical dataset lacks required source fields"
        )

    value_identity = get_physical_dataset_identity(dataset)
    facts = {
        "supply_version": _SUPPLY_VERSION,
        "plan_identity": plan.plan_identity,
        "reconciliation_id": reconciliation_id,
        "consumer_node_id": consumer_node_id,
        "input_ordinal": input_ordinal,
        "source_binding_identity": binding.source_binding_identity,
        "value_identity": value_identity,
    }
    return VerifiedRuntimeInputSupply(
        **facts,
        value=dataset,
        supply_identity=_identity(_supply_projection(**facts)),
        _token=_SUPPLY_TOKEN,
    )

def supply_validated_external_attestation(
    *,
    plan: AttestedReconciliationExecutionPlan,
    reconciliation_id: str,
    consumer_node_id: str,
    input_ordinal: int,
    attestation: ValidatedExternalAttestation,
) -> VerifiedRuntimeInputSupply:
    if type(plan) is not AttestedReconciliationExecutionPlan:
        raise TypeError(
            "plan must be an exact AttestedReconciliationExecutionPlan"
        )
    if type(reconciliation_id) is not str or not reconciliation_id:
        raise TypeError(
            "reconciliation_id must be a nonempty exact string"
        )
    if type(consumer_node_id) is not str or not consumer_node_id:
        raise TypeError(
            "consumer_node_id must be a nonempty exact string"
        )
    if type(input_ordinal) is not int or input_ordinal <= 0:
        raise ValueError(
            "input_ordinal must be a positive exact integer"
        )
    if type(attestation) is not ValidatedExternalAttestation:
        raise TypeError(
            "attestation must be an exact ValidatedExternalAttestation"
        )

    binding = _resolve_source_binding(
        plan,
        reconciliation_id,
        consumer_node_id,
        input_ordinal,
    )

    if binding.expected_state_kind != _EXTERNAL_ATTESTATION_STATE:
        raise ValueError(
            "source binding does not require a validated external attestation"
        )

    if binding.source_contract_id != "S15":
        raise ValueError(
            "external attestation source contract does not match binding"
        )

    if binding.required_members:
        raise ValueError(
            "external attestation binding cannot require package members"
        )

    if attestation.source_contract_id != binding.source_contract_id:
        raise ValueError(
            "external attestation source contract does not match binding"
        )

    available_fields = frozenset(
        (
            "attestation_id",
            "authority_id",
            "child_package_identity",
            "child_manifest_sha256",
            "record_identity",
            "issued_at_utc",
        )
    )

    if not set(binding.required_fields).issubset(available_fields):
        raise ValueError(
            "external attestation lacks required semantic fields"
        )

    value_identity = attestation.external_attestation_identity

    facts = {
        "supply_version": _SUPPLY_VERSION,
        "plan_identity": plan.plan_identity,
        "reconciliation_id": reconciliation_id,
        "consumer_node_id": consumer_node_id,
        "input_ordinal": input_ordinal,
        "source_binding_identity": binding.source_binding_identity,
        "value_identity": value_identity,
    }

    return VerifiedRuntimeInputSupply(
        **facts,
        value=attestation,
        supply_identity=_identity(_supply_projection(**facts)),
        _token=_SUPPLY_TOKEN,
    )

def supply_validated_runtime_observation_pair(
    *,
    plan: AttestedReconciliationExecutionPlan,
    reconciliation_id: str,
    consumer_node_id: str,
    input_ordinal: int,
    pair: ValidatedRuntimeObservationPair,
) -> VerifiedRuntimeInputSupply:
    if type(plan) is not AttestedReconciliationExecutionPlan:
        raise TypeError(
            "plan must be an exact AttestedReconciliationExecutionPlan"
        )
    if type(reconciliation_id) is not str or not reconciliation_id:
        raise TypeError(
            "reconciliation_id must be a nonempty exact string"
        )
    if type(consumer_node_id) is not str or not consumer_node_id:
        raise TypeError(
            "consumer_node_id must be a nonempty exact string"
        )
    if type(input_ordinal) is not int or input_ordinal <= 0:
        raise ValueError(
            "input_ordinal must be a positive exact integer"
        )
    if type(pair) is not ValidatedRuntimeObservationPair:
        raise TypeError(
            "pair must be an exact ValidatedRuntimeObservationPair"
        )

    # Re-establish the frozen A1 pair invariant before supply issuance.
    validated = validate_independent_runtime_observation_pair(
        pair.baseline,
        pair.independent_rerun,
    )
    if validated != pair:
        raise ValueError("runtime observation pair validation mismatch")

    binding = _resolve_source_binding(
        plan,
        reconciliation_id,
        consumer_node_id,
        input_ordinal,
    )

    if binding.expected_state_kind != _RUNTIME_OBSERVATION_PAIR_STATE:
        raise ValueError(
            "source binding does not require a runtime observation pair"
        )

    expected_members = {
        "S08": ("BASELINE",),
        "S09": ("INDEPENDENT_RERUN",),
    }

    expected_member = expected_members.get(binding.source_contract_id)
    if expected_member is None:
        raise ValueError(
            "runtime observation pair source contract is unsupported"
        )

    if binding.required_members != expected_member:
        raise ValueError(
            "runtime observation pair member binding mismatch"
        )

    required_fields = frozenset(
        ("relative_path", "bytes", "sha256", "run_identity")
    )
    if frozenset(binding.required_fields) != required_fields:
        raise ValueError(
            "runtime observation pair field binding mismatch"
        )

    if pair.baseline.source_id != "S08":
        raise ValueError("runtime observation baseline source mismatch")
    if pair.independent_rerun.source_id != "S09":
        raise ValueError("runtime observation rerun source mismatch")

    if binding.source_contract_id == "S08":
        selected = pair.baseline
    else:
        selected = pair.independent_rerun

    if selected.source_id != binding.source_contract_id:
        raise ValueError(
            "runtime observation source does not match binding"
        )

    value_identity = _runtime_pair_value_identity(pair)

    facts = {
        "supply_version": _SUPPLY_VERSION,
        "plan_identity": plan.plan_identity,
        "reconciliation_id": reconciliation_id,
        "consumer_node_id": consumer_node_id,
        "input_ordinal": input_ordinal,
        "source_binding_identity": binding.source_binding_identity,
        "value_identity": value_identity,
    }

    return VerifiedRuntimeInputSupply(
        **facts,
        value=pair,
        supply_identity=_identity(_supply_projection(**facts)),
        _token=_SUPPLY_TOKEN,
    )
