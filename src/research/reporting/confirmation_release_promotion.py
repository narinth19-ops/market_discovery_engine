from __future__ import annotations

from dataclasses import dataclass

from src.research.reporting.confirmation_release_package import (
    ConfirmationReleasePackage,
)
from src.research.reporting.confirmation_release_package_verifier import (
    verify_confirmation_release_package_identity,
)


@dataclass(frozen=True)
class ConfirmationReleasePromotion:
    package: ConfirmationReleasePackage

    def __init__(
        self,
        *,
        package: ConfirmationReleasePackage,
    ) -> None:
        if not isinstance(
            package,
            ConfirmationReleasePackage,
        ):
            raise TypeError(
                "package must be ConfirmationReleasePackage"
            )

        object.__setattr__(
            self,
            "package",
            package,
        )

    def promote(
        self,
        *,
        package: ConfirmationReleasePackage | None = None,
        package_identity: str | None = None,
    ) -> ConfirmationReleasePackage:
        if package is not None and package is not self.package:
            raise ValueError(
                "release package carrier mismatch"
            )

        identity = (
            package_identity
            if package_identity is not None
            else self.package.package_identity
        )

        verify_confirmation_release_package_identity(
            package_identity=identity,
            release_execution_bridge_identity=(
                self.package.release_execution_bridge_identity
            ),
            release_identity=self.package.release_identity,
            release_attestation_identity=(
                self.package.release_attestation_identity
            ),
            publication_identity=self.package.publication_identity,
            result_identity=self.package.result_identity,
        )

        return self.package
