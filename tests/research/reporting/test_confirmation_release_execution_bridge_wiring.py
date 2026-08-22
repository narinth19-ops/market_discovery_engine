from __future__ import annotations

import pytest


def test_confirmation_release_execution_requires_release_bridge() -> None:
    from src.research.reporting.confirmation_release_execution import (
        ConfirmationReleaseExecution,
    )

    with pytest.raises(TypeError):
        ConfirmationReleaseExecution(
            bridge="invalid",
        )


def test_confirmation_release_execution_accepts_release_bridge() -> None:
    from src.research.reporting.confirmation_execution_release_bridge import (
        ConfirmationExecutionReleaseBridge,
    )

    from src.research.reporting.confirmation_release_execution_bridge import (
        ConfirmationReleaseExecutionBridge,
    )

    bridge = ConfirmationExecutionReleaseBridge(
        execution_package_identity="sha256:" + "1" * 64,
        execution_identity="sha256:" + "2" * 64,
        result_identity="sha256:" + "3" * 64,
        publication_result=("artifact.json",),
        release_identity="sha256:" + "4" * 64,
    )

    release_bridge = ConfirmationReleaseExecutionBridge(
        bridge=bridge,
    )

    assert release_bridge.bridge is bridge


def test_confirmation_release_execution_bridge_identity_is_preserved() -> None:
    from src.research.reporting.confirmation_execution_release_bridge import (
        ConfirmationExecutionReleaseBridge,
    )

    from src.research.reporting.confirmation_release_execution_bridge import (
        ConfirmationReleaseExecutionBridge,
    )

    source = ConfirmationExecutionReleaseBridge(
        execution_package_identity="sha256:" + "1" * 64,
        execution_identity="sha256:" + "2" * 64,
        result_identity="sha256:" + "3" * 64,
        publication_result=("artifact.json",),
        release_identity="sha256:" + "4" * 64,
    )

    wrapped = ConfirmationReleaseExecutionBridge(
        bridge=source,
    )

    assert wrapped.bridge.bridge_identity == (
        source.bridge_identity
    )
