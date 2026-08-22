from __future__ import annotations

from unittest.mock import patch

import pytest

from src.research.reporting.confirmation_execution_release_bridge import (
    ConfirmationExecutionReleaseBridge,
)
from src.research.reporting.confirmation_release_authority import (
    ConfirmationReleaseAuthority,
)
from src.research.reporting.confirmation_release_execution import (
    ConfirmationReleaseExecution,
)
from src.research.reporting.confirmation_release_execution_bridge import (
    ConfirmationReleaseExecutionBridge,
)
from src.research.reporting.confirmation_release_package import (
    ConfirmationReleasePackage,
)
from src.research.reporting.confirmation_release_promotion import (
    ConfirmationReleasePromotion,
)


def _source_bridge() -> ConfirmationExecutionReleaseBridge:
    return ConfirmationExecutionReleaseBridge(
        execution_package_identity="sha256:" + "1" * 64,
        execution_identity="sha256:" + "2" * 64,
        result_identity="sha256:" + "3" * 64,
        publication_result=("artifact.json",),
        release_identity="sha256:" + "4" * 64,
    )


def _authority() -> ConfirmationReleaseAuthority:
    return ConfirmationReleaseAuthority(
        publication_chain_identity="sha256:" + "5" * 64,
        release_chain_identity="sha256:" + "4" * 64,
        publication_package_identity="sha256:" + "6" * 64,
    )


def _promotion() -> ConfirmationReleasePromotion:
    return ConfirmationReleasePromotion(
        package=ConfirmationReleasePackage(
            release_execution_bridge_identity="sha256:" + "a" * 64,
            release_identity="sha256:" + "4" * 64,
            release_attestation_identity="sha256:" + "b" * 64,
            publication_identity="sha256:" + "c" * 64,
            result_identity="sha256:" + "d" * 64,
        ),
        )


def _execution(
    bridge,
    promotion: ConfirmationReleasePromotion,
) -> ConfirmationReleaseExecution:
    return ConfirmationReleaseExecution(
        bridge=bridge,
        authority=_authority(),
        promotion=promotion,
    )


def test_release_execution_preserves_canonical_bridge_identity() -> None:
    bridge = ConfirmationReleaseExecutionBridge(
        bridge=_source_bridge(),
    )
    execution = _execution(bridge, _promotion())

    assert execution.bridge is bridge
    assert (
        execution.bridge.release_execution_bridge_identity
        == bridge.release_execution_bridge_identity
    )


def test_release_execution_rejects_reconstructed_bridge_carrier() -> None:
    canonical = ConfirmationReleaseExecutionBridge(
        bridge=_source_bridge(),
    )

    class ReconstructedBridge:
        bridge = canonical.bridge
        release_execution_bridge_identity = (
            canonical.release_execution_bridge_identity
        )

    with pytest.raises(TypeError, match="ConfirmationReleaseExecutionBridge"):
        _execution(ReconstructedBridge(), _promotion())


def test_release_execution_rejects_stale_bridge_identity_before_promotion() -> None:
    bridge = ConfirmationReleaseExecutionBridge(
        bridge=_source_bridge(),
    )
    promotion = _promotion()
    execution = _execution(bridge, promotion)

    object.__setattr__(
        bridge.bridge,
        "bridge_identity",
        "sha256:" + "9" * 64,
    )

    with patch.object(
        ConfirmationReleasePromotion,
        "promote",
        return_value="released",
    ) as promote:
        with pytest.raises(ValueError, match="bridge identity"):
            execution.execute()

        promote.assert_not_called()
