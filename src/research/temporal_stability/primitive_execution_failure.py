"""Shared typed failure boundary for A7 primitive runtime execution."""

from __future__ import annotations

from src.research.temporal_stability.primitive_contract_domain import (
    A7FailureCode,
)


__all__ = (
    "PrimitiveExecutionError",
)


_MESSAGE_OMITTED = object()


class PrimitiveExecutionError(ValueError):
    def __init__(
        self,
        message: object = _MESSAGE_OMITTED,
        *,
        failure_code: A7FailureCode,
    ) -> None:
        if type(failure_code) is not A7FailureCode:
            raise TypeError(
                "failure_code must be an exact A7FailureCode"
            )

        if (
            message is not _MESSAGE_OMITTED
            and type(message) is not str
        ):
            raise TypeError(
                "message must be an exact string when supplied"
            )

        resolved_message = (
            failure_code.value
            if message is _MESSAGE_OMITTED
            else message
        )

        super().__init__(resolved_message)

        object.__setattr__(
            self,
            "_failure_code",
            failure_code,
        )
        object.__setattr__(
            self,
            "_locked",
            True,
        )

    def __setattr__(
        self,
        name: str,
        value: object,
    ) -> None:
        if getattr(self, "_locked", False) and name in {
            "_failure_code",
            "failure_code",
            "args",
        }:
            raise AttributeError(
                "primitive execution error state is immutable"
            )

        super().__setattr__(name, value)

    @property
    def failure_code(self) -> A7FailureCode:
        return self._failure_code
