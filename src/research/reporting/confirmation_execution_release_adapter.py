from __future__ import annotations


class ConfirmationExecutionReleaseAdapter:
    def __init__(
        self,
        *,
        release_execution,
    ) -> None:
        if not hasattr(
            release_execution,
            "execute",
        ):
            raise TypeError(
                "release_execution must expose execute"
            )

        self.release_execution = release_execution

    def execute(
        self,
        *,
        bridge,
    ):
        if not hasattr(
            bridge,
            "release_identity",
        ):
            raise TypeError(
                "bridge must expose release_identity"
            )

        return self.release_execution.execute()
