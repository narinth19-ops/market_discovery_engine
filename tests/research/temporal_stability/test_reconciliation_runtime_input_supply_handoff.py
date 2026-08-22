"""RED contract for reconciliation runtime input supply handoff."""

from __future__ import annotations

import importlib
import inspect

import pytest

from src.research.temporal_stability.attested_reconciliation_execution_plan import (
    AttestedReconciliationExecutionPlan,
)
from src.research.temporal_stability.reconciliation_runtime_input_supply import (
    VerifiedRuntimeInputSupply,
)
from src.research.temporal_stability.runtime_observations import (
    ValidatedRuntimeObservationPair,
)


MODULE = (
    "src.research.temporal_stability."
    "reconciliation_runtime_input_supply_handoff"
)


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(
            f"reconciliation runtime input supply handoff missing: {error}"
        )


def test_public_api_is_exact() -> None:
    module = _module()

    assert module.__all__ == (
        "supply_reconciliation_runtime_observation_pair",
    )


def test_handoff_has_exact_boundary() -> None:
    module = _module()

    signature = inspect.signature(
        module.supply_reconciliation_runtime_observation_pair
    )

    assert tuple(signature.parameters) == (
        "plan",
        "reconciliation_id",
        "consumer_node_id",
        "input_ordinal",
        "pair",
    )

    assert signature.parameters["plan"].annotation in (
        AttestedReconciliationExecutionPlan,
        "AttestedReconciliationExecutionPlan",
    )
    assert signature.parameters["reconciliation_id"].annotation in (
        str,
        "str",
    )
    assert signature.parameters["consumer_node_id"].annotation in (
        str,
        "str",
    )
    assert signature.parameters["input_ordinal"].annotation in (
        int,
        "int",
    )
    assert signature.parameters["pair"].annotation in (
        ValidatedRuntimeObservationPair,
        "ValidatedRuntimeObservationPair",
    )
    assert signature.return_annotation in (
        VerifiedRuntimeInputSupply,
        "VerifiedRuntimeInputSupply",
    )


def test_handoff_delegates_to_runtime_input_supply_boundary() -> None:
    source = inspect.getsource(_module())

    assert "supply_validated_runtime_observation_pair" in source


def test_handoff_does_not_resolve_source_binding() -> None:
    source = inspect.getsource(_module())

    assert "_resolve_source_binding(" not in source
    assert "source_binding_identity" not in source


def test_handoff_does_not_own_value_or_supply_identity() -> None:
    source = inspect.getsource(_module())

    assert "_runtime_pair_value_identity(" not in source
    assert "_supply_projection(" not in source
    assert "supply_identity" not in source
    assert "value_identity" not in source


def test_handoff_does_not_validate_pair() -> None:
    source = inspect.getsource(_module())

    assert "validate_independent_runtime_observation_pair(" not in source


def test_handoff_does_not_construct_supply_directly() -> None:
    source = inspect.getsource(_module())

    assert "VerifiedRuntimeInputSupply(" not in source


def test_handoff_does_not_execute_reconciliation() -> None:
    source = inspect.getsource(_module())

    forbidden = (
        "execute_reconciliation_plan(",
        "execute_reconciliation_invocation(",
        "project_reconciliation_node_inputs(",
    )

    for call in forbidden:
        assert call not in source


def test_handoff_rejects_nonvalidated_pair() -> None:
    module = _module()

    with pytest.raises(
        TypeError,
        match="pair must be an exact ValidatedRuntimeObservationPair",
    ):
        module.supply_reconciliation_runtime_observation_pair(
            plan=object(),
            reconciliation_id="RECON_001",
            consumer_node_id="NODE_001",
            input_ordinal=1,
            pair=object(),
        )


def test_handoff_forwards_exact_supply_inputs(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _module()

    plan = object.__new__(AttestedReconciliationExecutionPlan)
    pair = object.__new__(ValidatedRuntimeObservationPair)
    expected = object.__new__(VerifiedRuntimeInputSupply)

    observed: dict[str, object] = {}

    def fake_supply_validated_runtime_observation_pair(
        *,
        plan,
        reconciliation_id,
        consumer_node_id,
        input_ordinal,
        pair,
    ):
        observed.update(
            {
                "plan": plan,
                "reconciliation_id": reconciliation_id,
                "consumer_node_id": consumer_node_id,
                "input_ordinal": input_ordinal,
                "pair": pair,
            }
        )
        return expected

    monkeypatch.setattr(
        module,
        "supply_validated_runtime_observation_pair",
        fake_supply_validated_runtime_observation_pair,
    )

    result = module.supply_reconciliation_runtime_observation_pair(
        plan=plan,
        reconciliation_id="RECON_017",
        consumer_node_id="NODE_004",
        input_ordinal=3,
        pair=pair,
    )

    assert result is expected
    assert observed == {
        "plan": plan,
        "reconciliation_id": "RECON_017",
        "consumer_node_id": "NODE_004",
        "input_ordinal": 3,
        "pair": pair,
    }
