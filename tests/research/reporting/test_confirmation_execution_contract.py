from src.research.reporting.confirmation_execution_contract import (
    ConfirmationExecutionContract,
)


def test_contract_preserves_manifest_identity() -> None:
    manifest_identity = "sha256:" + "a" * 64

    contract = ConfirmationExecutionContract(
        manifest_identity=manifest_identity,
    )

    assert (
        contract.manifest_identity
        is manifest_identity
    )


def test_contract_identity_is_deterministic() -> None:
    manifest_identity = "sha256:" + "a" * 64

    first = ConfirmationExecutionContract(
        manifest_identity=manifest_identity,
    )

    second = ConfirmationExecutionContract(
        manifest_identity=manifest_identity,
    )

    assert (
        first.contract_identity
        ==
        second.contract_identity
    )


def test_contract_rejects_invalid_manifest_identity() -> None:
    import pytest

    with pytest.raises(ValueError):
        ConfirmationExecutionContract(
            manifest_identity="invalid",
        )
