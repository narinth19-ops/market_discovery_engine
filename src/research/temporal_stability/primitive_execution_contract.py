"""Canonical execution contract constants for A7 primitive execution."""

from __future__ import annotations


__all__ = (
    "EXECUTION_VALIDATION_STAGE_SEQUENCE",
)


EXECUTION_VALIDATION_STAGE_SEQUENCE = (
    "BINDING_VALIDATED",
    "DISPATCH_VALIDATED",
    "CONTRACT_RESOLVED",
    "INPUT_VALIDATED",
    "IMPLEMENTATION_RESOLVED",
    "HANDLER_EXECUTED",
    "OUTPUT_VALIDATED",
    "RESULT_CREATED",
    "AUDIT_CREATED",
)
