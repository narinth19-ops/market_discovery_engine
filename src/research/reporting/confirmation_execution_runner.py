from __future__ import annotations

from dataclasses import dataclass

from src.research.reporting.confirmation_execution_runtime import (
    ConfirmationExecutionRuntime,
)

from src.research.reporting.confirmation_publication_execution import (
    ConfirmationPublicationExecution,
)

from src.research.reporting.confirmation_release_execution import (
    ConfirmationReleaseExecution,
)


@dataclass(frozen=True)
class ConfirmationExecutionRunner:
    execution_runtime: ConfirmationExecutionRuntime
    publication_execution: ConfirmationPublicationExecution
    release_execution: ConfirmationReleaseExecution
    execution_package_builder: object
    execution_boundary_builder: object
    execution_release_bridge_builder: object
    execution_release_adapter: object

    def __init__(
        self,
        *,
        execution_runtime: ConfirmationExecutionRuntime,
        publication_execution: ConfirmationPublicationExecution,
        release_execution: ConfirmationReleaseExecution,
        execution_package_builder: object,
        execution_boundary_builder: object,
        execution_release_bridge_builder: object,
        execution_release_adapter: object,
    ) -> None:

        if not hasattr(
            execution_runtime,
            "execute",
        ):
            raise TypeError(
                "execution_runtime must expose execute"
            )

        if not hasattr(
            publication_execution,
            "execute",
        ):
            raise TypeError(
                "publication_execution must expose execute"
            )

        if not hasattr(
            release_execution,
            "execute",
        ):
            raise TypeError(
                "release_execution must expose execute"
            )

        object.__setattr__(
            self,
            "execution_runtime",
            execution_runtime,
        )

        object.__setattr__(
            self,
            "publication_execution",
            publication_execution,
        )

        object.__setattr__(
            self,
            "release_execution",
            release_execution,
        )

        object.__setattr__(
            self,
            "execution_package_builder",
            execution_package_builder,
        )

        object.__setattr__(
            self,
            "execution_boundary_builder",
            execution_boundary_builder,
        )

        object.__setattr__(
            self,
            "execution_release_bridge_builder",
            execution_release_bridge_builder,
        )

        object.__setattr__(
            self,
            "execution_release_adapter",
            execution_release_adapter,
        )

    def run(
        self,
        *,
        request: dict[str, str],
    ):
        execution_result = (
            self.execution_runtime.execute(
                candidate_manifest_identity=(
                    request["candidate_manifest_identity"]
                ),
                execution_contract_identity=(
                    request["execution_contract_identity"]
                ),
                future_input_identity=(
                    request["future_input_identity"]
                ),
            )
        )

        execution_boundary = (
            self.execution_boundary_builder.build(
                result=execution_result,
            )
        )

        execution_package = (
            self.execution_package_builder.build(
                result=execution_result,
                boundary=execution_boundary,
            )
        )

        publication_result = (
            self.publication_execution.execute(
                execution_package,
            )
        )

        execution_release_bridge = (
            self.execution_release_bridge_builder.build(
                package=execution_package,
            publication_result=publication_result,
                release_identity=(
                    self.release_execution.authority.release_chain_identity
                ),
            )
        )

        return self.execution_release_adapter.execute(
            bridge=execution_release_bridge,
        )
