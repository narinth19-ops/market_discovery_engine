from __future__ import annotations

from src.research.reporting.confirmation_execution_package import (
    ConfirmationExecutionPackage,
)

from src.research.reporting.confirmation_execution_release_bridge import (
    ConfirmationExecutionReleaseBridge,
)


def _require_sha256(
    value: str,
    field_name: str,
) -> None:
    if not isinstance(value, str):
        raise TypeError(
            f"{field_name} must be str"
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


class ConfirmationExecutionReleaseBridgeBuilder:
    def build(
        self,
        *,
        package: ConfirmationExecutionPackage,
        publication_result: tuple[str, ...],
        release_identity: str,
    ) -> ConfirmationExecutionReleaseBridge:

        if not isinstance(
            package,
            ConfirmationExecutionPackage,
        ):
            raise TypeError(
                "package must be ConfirmationExecutionPackage"
            )

        _require_sha256(
            release_identity,
            "release_identity",
        )

        return ConfirmationExecutionReleaseBridge(
            execution_package_identity=(
                package.package_identity
            ),
            execution_identity=(
                package.execution_identity
            ),
            result_identity=(
                package.result_identity
            ),
            publication_result=publication_result,
            release_identity=release_identity,
        )
