from __future__ import annotations

from dataclasses import dataclass

from src.research.provenance.canonical import (
    compute_research_run_id,
)


CONFIRMATION_EXECUTION_RELEASE_BRIDGE_CONTRACT_VERSION = 1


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


def _require_publication_result(
    value: tuple[str, ...],
) -> None:
    if type(value) is not tuple:
        raise TypeError("publication_result must be tuple")

    if any(not isinstance(item, str) for item in value):
        raise TypeError(
            "publication_result members must be str"
        )


def compute_confirmation_execution_release_bridge_identity(
    *,
    execution_package_identity: str,
    execution_identity: str,
    result_identity: str,
    publication_result: tuple[str, ...],
    release_identity: str,
) -> str:
    for field_name, value in (
        (
            "execution_package_identity",
            execution_package_identity,
        ),
        (
            "execution_identity",
            execution_identity,
        ),
        (
            "result_identity",
            result_identity,
        ),
        (
            "release_identity",
            release_identity,
        ),
    ):
        _require_sha256(
            value,
            field_name,
        )

    _require_publication_result(publication_result)

    return compute_research_run_id(
        {
            "confirmation_execution_release_bridge_contract_version": (
                CONFIRMATION_EXECUTION_RELEASE_BRIDGE_CONTRACT_VERSION
            ),
            "execution_package_identity": (
                execution_package_identity
            ),
            "execution_identity": execution_identity,
            "result_identity": result_identity,
            "publication_result": list(publication_result),
            "release_identity": release_identity,
        }
    )


@dataclass(frozen=True)
class ConfirmationExecutionReleaseBridge:
    bridge_identity: str
    execution_package_identity: str
    execution_identity: str
    result_identity: str
    publication_result: tuple[str, ...]
    release_identity: str

    def __init__(
        self,
        *,
        execution_package_identity: str,
        execution_identity: str,
        result_identity: str,
        publication_result: tuple[str, ...],
        release_identity: str,
    ) -> None:
        object.__setattr__(
            self,
            "execution_package_identity",
            execution_package_identity,
        )

        object.__setattr__(
            self,
            "execution_identity",
            execution_identity,
        )

        object.__setattr__(
            self,
            "result_identity",
            result_identity,
        )

        object.__setattr__(
            self,
            "publication_result",
            publication_result,
        )

        object.__setattr__(
            self,
            "release_identity",
            release_identity,
        )

        object.__setattr__(
            self,
            "bridge_identity",
            compute_confirmation_execution_release_bridge_identity(
                execution_package_identity=(
                    execution_package_identity
                ),
                execution_identity=execution_identity,
                result_identity=result_identity,
                publication_result=publication_result,
                release_identity=release_identity,
            ),
        )
