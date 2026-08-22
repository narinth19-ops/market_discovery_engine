"""Canonical input projection boundary for reconciliation execution."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re

from .attested_reconciliation_execution_plan import (
    AuthorityValueInputBinding,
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


def _canonical_value(value: object) -> object:
    if hasattr(value, "__dict__"):
        return repr(value)

    return value


@dataclass(frozen=True)
class ReconciliationPrimitiveInvocation:
    primitive_id: PrimitiveId
    node_id: str
    inputs: tuple[object, ...]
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
                "inputs": [
                    _canonical_value(value)
                    for value in self.inputs
                ],
            }
        )

        if self.invocation_identity != expected:
            raise ValueError(
                "invocation_identity mismatch"
            )


def project_reconciliation_node_inputs(
    node: ReconciliationExecutionNode,
    supplies: tuple[VerifiedRuntimeInputSupply, ...],
    prior_outputs: tuple[tuple[str, object], ...],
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

    values: list[object] = []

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

            values.append(selected.value)

        elif type(binding) is TypedLiteralInputBinding:
            values.append(binding.value)

        elif type(binding) is AuthorityValueInputBinding:
            values.append(
                binding.payload_projection_identity
            )

        else:
            raise ValueError(
                "unsupported input binding"
            )

    facts = {
        "primitive_id": node.primitive_id.value,
        "node_id": node.node_id,
        "inputs": [
            _canonical_value(value)
            for value in values
        ],
    }

    return ReconciliationPrimitiveInvocation(
        primitive_id=node.primitive_id,
        node_id=node.node_id,
        inputs=tuple(values),
        invocation_identity=_identity(facts),
    )
