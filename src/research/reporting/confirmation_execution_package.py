from __future__ import annotations

from dataclasses import dataclass

from src.research.provenance.canonical import (
    compute_research_run_id,
)


CONFIRMATION_EXECUTION_PACKAGE_CONTRACT_VERSION = 1


def _require_sha256(
    value: str,
    field_name: str,
) -> None:
    if not isinstance(value, str):
        raise ValueError(
            f"{field_name} must be sha256 identity"
        )

    digest = value.removeprefix("sha256:")

    if (
        not value.startswith("sha256:")
        or len(digest) != 64
        or any(
            character not in "0123456789abcdef"
            for character in digest
        )
    ):
        raise ValueError(
            f"{field_name} must be sha256:<64 lowercase hex>"
        )


def compute_confirmation_execution_package_identity(
    *,
    candidate_manifest_identity: str,
    execution_contract_identity: str,
    execution_identity: str,
    future_input_identity: str,
    execution_boundary_identity: str,
    result_identity: str,
) -> str:
    return compute_research_run_id(
        {
            "confirmation_execution_package_contract_version": (
                CONFIRMATION_EXECUTION_PACKAGE_CONTRACT_VERSION
            ),
            "candidate_manifest_identity": (
                candidate_manifest_identity
            ),
            "execution_contract_identity": (
                execution_contract_identity
            ),
            "execution_identity": (
                execution_identity
            ),
            "future_input_identity": (
                future_input_identity
            ),
            "execution_boundary_identity": (
                execution_boundary_identity
            ),
            "result_identity": (
                result_identity
            ),
        }
    )


@dataclass(frozen=True)
class ConfirmationExecutionPackage:
    package_identity: str
    candidate_manifest_identity: str
    execution_contract_identity: str
    execution_identity: str
    future_input_identity: str
    execution_boundary_identity: str
    result_identity: str

    def __init__(
        self,
        *,
        candidate_manifest_identity: str,
        execution_contract_identity: str,
        execution_identity: str,
        future_input_identity: str,
        execution_boundary_identity: str,
        result_identity: str,
    ) -> None:
        for field_name, value in (
            (
                "candidate_manifest_identity",
                candidate_manifest_identity,
            ),
            (
                "execution_contract_identity",
                execution_contract_identity,
            ),
            (
                "execution_identity",
                execution_identity,
            ),
            (
                "future_input_identity",
                future_input_identity,
            ),
            (
                "execution_boundary_identity",
                execution_boundary_identity,
            ),
            (
                "result_identity",
                result_identity,
            ),
        ):
            _require_sha256(
                value,
                field_name,
            )

        identity = (
            compute_confirmation_execution_package_identity(
                candidate_manifest_identity=(
                    candidate_manifest_identity
                ),
                execution_contract_identity=(
                    execution_contract_identity
                ),
                execution_identity=(
                    execution_identity
                ),
                future_input_identity=(
                    future_input_identity
                ),
                execution_boundary_identity=(
                    execution_boundary_identity
                ),
                result_identity=result_identity,
            )
        )

        object.__setattr__(
            self,
            "package_identity",
            identity,
        )

        object.__setattr__(
            self,
            "candidate_manifest_identity",
            candidate_manifest_identity,
        )

        object.__setattr__(
            self,
            "execution_contract_identity",
            execution_contract_identity,
        )

        object.__setattr__(
            self,
            "execution_identity",
            execution_identity,
        )

        object.__setattr__(
            self,
            "future_input_identity",
            future_input_identity,
        )

        object.__setattr__(
            self,
            "execution_boundary_identity",
            execution_boundary_identity,
        )

        object.__setattr__(
            self,
            "result_identity",
            result_identity,
        )
