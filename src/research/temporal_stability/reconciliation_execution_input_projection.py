"""Canonical input projection boundary for reconciliation execution."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re

from .attested_reconciliation_execution_plan import (
    AuthorityValueInputBinding,
    CanonicalBooleanValue,
    CanonicalIntegerValue,
    CanonicalMappingValue,
    CanonicalNullValue,
    CanonicalSequenceValue,
    CanonicalUtf8StringValue,
    PriorOutputBinding,
    ReconciliationExecutionNode,
    SourceInputBinding,
    TypedLiteralInputBinding,
)
from .primitive_contract_domain import PrimitiveId
from .reconciliation_runtime_input_supply import (
    VerifiedRuntimeInputSupply,
)


__all__ = (
    "ReconciliationPrimitiveInvocation",
    "project_reconciliation_node_inputs",
)


_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")


def _identity(value: object) -> str:
    encoded = json.dumps(
        value,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def _project_identity_value(value: object) -> object:
    if type(value) is CanonicalNullValue:
        return {"type": "NULL"}
    if type(value) is CanonicalBooleanValue:
        return {"type": "BOOLEAN", "value": value.value}
    if type(value) is CanonicalIntegerValue:
        return {"type": "INTEGER", "value": value.value}
    if type(value) is CanonicalUtf8StringValue:
        return {"type": "UTF8_STRING", "value": value.value}
    if type(value) is CanonicalSequenceValue:
        return {
            "type": "SEQUENCE",
            "items": [
                _project_identity_value(item)
                for item in value.items
            ],
        }
    if type(value) is CanonicalMappingValue:
        return {
            "type": "MAPPING",
            "entries": [
                {
                    "key": key,
                    "value": _project_identity_value(item),
                }
                for key, item in value.entries
            ],
        }
    raise TypeError("unsupported canonical input identity projection")


def _tagged_identity_value(
    kind: str,
    **values: object,
) -> CanonicalMappingValue:
    return CanonicalMappingValue(
        (
            ("kind", CanonicalUtf8StringValue(kind)),
            *tuple(values.items()),
        )
    )


@dataclass(frozen=True)
class ReconciliationPrimitiveInvocation:
    primitive_id: PrimitiveId
    node_id: str
    inputs: tuple[object, ...]
    input_identity_projection: tuple[object, ...]
    invocation_identity: str

    def __post_init__(self) -> None:
        if type(self.primitive_id) is not PrimitiveId:
            raise TypeError(
                "primitive_id must be exact PrimitiveId"
            )

        if type(self.node_id) is not str or not self.node_id:
            raise TypeError(
                "node_id must be nonempty string"
            )

        if type(self.inputs) is not tuple:
            raise TypeError(
                "inputs must be exact tuple"
            )

        if type(self.input_identity_projection) is not tuple:
            raise TypeError(
                "input_identity_projection must be exact tuple"
            )

        projected_inputs = [
            _project_identity_value(value)
            for value in self.input_identity_projection
        ]

        if (
            type(self.invocation_identity) is not str
            or _IDENTITY.fullmatch(
                self.invocation_identity
            ) is None
        ):
            raise ValueError(
                "invocation_identity must be SHA256 identity"
            )

        expected = _identity(
            {
                "primitive_id": self.primitive_id.value,
                "node_id": self.node_id,
                "input_identity_projection": projected_inputs,
            }
        )

        if self.invocation_identity != expected:
            raise ValueError(
                "invocation_identity mismatch"
            )


def project_reconciliation_node_inputs(
    node: ReconciliationExecutionNode,
    supplies: tuple[VerifiedRuntimeInputSupply, ...],
    prior_outputs: tuple[object, ...],
) -> ReconciliationPrimitiveInvocation:

    if type(node) is not ReconciliationExecutionNode:
        raise TypeError(
            "node must be exact ReconciliationExecutionNode"
        )

    if type(supplies) is not tuple:
        raise TypeError(
            "supplies must be exact tuple"
        )

    if type(prior_outputs) is not tuple:
        raise TypeError(
            "prior_outputs must be exact tuple"
        )

    execution_values: list[object] = []
    identity_values: list[object] = []

    for binding in node.ordered_inputs:

        if type(binding) is SourceInputBinding:
            matches = tuple(
                value
                for value in supplies
                if (
                    value.consumer_node_id == node.node_id
                    and value.input_ordinal
                    == binding.input_ordinal
                )
            )

            if len(matches) != 1:
                raise ValueError(
                    "source supply does not resolve exactly once"
                )

            selected = matches[0]

            if selected.reconciliation_id != node.reconciliation_id:
                raise ValueError(
                    "source supply reconciliation mismatch"
                )

            if (
                selected.source_binding_identity
                != binding.source_binding_identity
            ):
                raise ValueError(
                    "source supply binding mismatch"
                )

            execution_values.append(selected.value)
            identity_values.append(
                _tagged_identity_value(
                    "SOURCE",
                    value_identity=CanonicalUtf8StringValue(
                        selected.value_identity
                    ),
                )
            )

        elif type(binding) is TypedLiteralInputBinding:
            execution_values.append(binding.value)
            identity_values.append(
                _tagged_identity_value(
                    "TYPED_LITERAL",
                    declared_type=CanonicalUtf8StringValue(
                        binding.declared_type
                    ),
                    value=binding.value,
                )
            )

        elif type(binding) is AuthorityValueInputBinding:
            execution_values.append(
                binding.payload_projection_identity
            )
            identity_values.append(
                _tagged_identity_value(
                    "AUTHORITY_VALUE",
                    payload_projection_identity=(
                        CanonicalUtf8StringValue(
                            binding.payload_projection_identity
                        )
                    ),
                )
            )

        elif type(binding) is PriorOutputBinding:
            matches = tuple(
                prior
                for prior in prior_outputs
                if (
                    getattr(prior, "reconciliation_id", None)
                    == node.reconciliation_id
                    and getattr(prior, "producer_node_id", None)
                    == binding.producer_node_id
                    and getattr(prior, "output_binding", None)
                    == binding.output_binding
                )
            )

            if len(matches) != 1:
                raise ValueError(
                    "prior output does not resolve exactly once"
                )

            selected = matches[0]
            execution_values.append(selected.output)
            identity_values.append(
                _tagged_identity_value(
                    "PRIOR_OUTPUT",
                    reconciliation_id=CanonicalUtf8StringValue(
                        node.reconciliation_id
                    ),
                    producer_node_id=CanonicalUtf8StringValue(
                        binding.producer_node_id
                    ),
                    output_binding=CanonicalUtf8StringValue(
                        binding.output_binding
                    ),
                    output_identity=CanonicalUtf8StringValue(
                        selected.output_identity
                    ),
                )
            )

        else:
            raise ValueError(
                "unsupported input binding"
            )

    facts = {
        "primitive_id": node.primitive_id.value,
        "node_id": node.node_id,
        "input_identity_projection": [
            _project_identity_value(value)
            for value in identity_values
        ],
    }

    return ReconciliationPrimitiveInvocation(
        primitive_id=node.primitive_id,
        node_id=node.node_id,
        inputs=tuple(execution_values),
        input_identity_projection=tuple(identity_values),
        invocation_identity=_identity(facts),
    )
