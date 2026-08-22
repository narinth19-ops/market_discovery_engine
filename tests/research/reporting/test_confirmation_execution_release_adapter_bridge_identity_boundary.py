from __future__ import annotations

import pytest

from src.research.reporting.confirmation_execution_release_adapter import (
    ConfirmationExecutionReleaseAdapter,
)
from src.research.reporting.confirmation_execution_release_bridge import (
    ConfirmationExecutionReleaseBridge,
)
from src.research.reporting.confirmation_release_execution_bridge import (
    ConfirmationReleaseExecutionBridge,
)


def _bridge() -> ConfirmationExecutionReleaseBridge:
    return ConfirmationExecutionReleaseBridge(
        execution_package_identity="sha256:" + "1" * 64,
        execution_identity="sha256:" + "2" * 64,
        result_identity="sha256:" + "3" * 64,
        publication_result=("artifact.json",),
        release_identity="sha256:" + "4" * 64,
    )


class _ReleaseExecution:
    def __init__(
        self,
        bridge: ConfirmationExecutionReleaseBridge,
    ) -> None:
        self.bridge = ConfirmationReleaseExecutionBridge(
            bridge=bridge,
        )
        self.calls: list[ConfirmationExecutionReleaseBridge] = []

    def execute(self) -> str:
        self.calls.append(self.bridge.bridge)
        return "released"


def test_adapter_preserves_exact_verified_bridge_into_release_execution() -> None:
    bridge = _bridge()
    publication_result = bridge.publication_result
    release_execution = _ReleaseExecution(bridge)
    adapter = ConfirmationExecutionReleaseAdapter(
        release_execution=release_execution,
    )

    assert adapter.execute(bridge=bridge) == "released"
    assert release_execution.calls == [bridge]
    assert release_execution.calls[0] is bridge
    assert release_execution.calls[0].bridge_identity == bridge.bridge_identity
    assert release_execution.calls[0].publication_result is publication_result


def test_adapter_rejects_reconstructed_bridge_before_release_execution() -> None:
    ingress_bridge = _bridge()
    reconstructed_bridge = _bridge()
    assert reconstructed_bridge is not ingress_bridge
    assert reconstructed_bridge.bridge_identity == ingress_bridge.bridge_identity

    release_execution = _ReleaseExecution(reconstructed_bridge)
    adapter = ConfirmationExecutionReleaseAdapter(
        release_execution=release_execution,
    )

    with pytest.raises(ValueError, match="bridge"):
        adapter.execute(bridge=ingress_bridge)

    assert release_execution.calls == []


def test_adapter_rejects_mutated_publication_result_before_release_execution() -> None:
    bridge = _bridge()
    release_execution = _ReleaseExecution(bridge)
    adapter = ConfirmationExecutionReleaseAdapter(
        release_execution=release_execution,
    )

    object.__setattr__(
        bridge,
        "publication_result",
        ("mutated.json",),
    )

    with pytest.raises(ValueError, match="bridge identity"):
        adapter.execute(bridge=bridge)

    assert release_execution.calls == []
