from __future__ import annotations

import importlib

import pytest

from src.research.temporal_stability.primitive_contract_domain import (
    A7FailureCode,
)
from src.research.temporal_stability.primitive_execution_failure import (
    PrimitiveExecutionError,
)


MODULE = "src.research.temporal_stability.legacy_parameter_binding"

PUBLIC_API = (
    "bind_duplicate_class_legacy_token",
    "bind_manifest_mode_legacy_token",
)


def _module():
    return importlib.import_module(MODULE)


def test_public_api_is_exact() -> None:
    module = _module()

    assert module.__all__ == PUBLIC_API


@pytest.mark.parametrize(
    ("legacy", "canonical"),
    (
        ("non_duplicate", "NON_DUPLICATE"),
        ("identical", "IDENTICAL"),
        ("conflicting", "CONFLICTING"),
        ("any", "ANY_DUPLICATE"),
    ),
)
def test_duplicate_class_legacy_tokens_bind_exactly(
    legacy: str,
    canonical: str,
) -> None:
    module = _module()

    assert (
        module.bind_duplicate_class_legacy_token(legacy)
        == canonical
    )


@pytest.mark.parametrize(
    ("legacy", "canonical"),
    (
        ("missing", "MISSING"),
        ("hash_or_bytes", "HASH_OR_BYTES"),
        ("unexpected", "UNEXPECTED"),
    ),
)
def test_manifest_mode_legacy_tokens_bind_exactly(
    legacy: str,
    canonical: str,
) -> None:
    module = _module()

    assert (
        module.bind_manifest_mode_legacy_token(legacy)
        == canonical
    )


@pytest.mark.parametrize(
    "binder",
    (
        "bind_duplicate_class_legacy_token",
        "bind_manifest_mode_legacy_token",
    ),
)
def test_legacy_binding_requires_exact_string_carrier(
    binder: str,
) -> None:
    module = _module()
    function = getattr(module, binder)

    for invalid in (
        None,
        1,
        True,
        b"missing",
    ):
        with pytest.raises(TypeError):
            function(invalid)


@pytest.mark.parametrize(
    ("binder", "invalid"),
    (
        ("bind_duplicate_class_legacy_token", ""),
        ("bind_duplicate_class_legacy_token", "CONFLICTING"),
        ("bind_duplicate_class_legacy_token", "Conflicting"),
        ("bind_duplicate_class_legacy_token", "conflicting "),
        ("bind_duplicate_class_legacy_token", " one_to_many"),
        ("bind_manifest_mode_legacy_token", ""),
        ("bind_manifest_mode_legacy_token", "MISSING"),
        ("bind_manifest_mode_legacy_token", "Missing"),
        ("bind_manifest_mode_legacy_token", "missing "),
        ("bind_manifest_mode_legacy_token", "reject"),
    ),
)
def test_unknown_or_noncanonical_legacy_token_fails_closed(
    binder: str,
    invalid: str,
) -> None:
    module = _module()
    function = getattr(module, binder)

    with pytest.raises(PrimitiveExecutionError) as raised:
        function(invalid)

    assert (
        raised.value.failure_code
        is A7FailureCode.PARAMETER_SCHEMA_FAILURE
    )


def test_binding_is_case_sensitive_and_does_not_normalize() -> None:
    module = _module()

    invalid = (
        "Conflicting",
        " conflicting",
        "conflicting ",
        "hash-or-bytes",
        "hash or bytes",
        "Unexpected",
    )

    for token in invalid:
        function = (
            module.bind_duplicate_class_legacy_token
            if "conflict" in token.lower()
            else module.bind_manifest_mode_legacy_token
        )

        with pytest.raises(PrimitiveExecutionError) as raised:
            function(token)

        assert (
            raised.value.failure_code
            is A7FailureCode.PARAMETER_SCHEMA_FAILURE
        )


def test_binders_do_not_accept_unowned_legacy_tokens() -> None:
    module = _module()

    for token in (
        "one_to_many",
        "reject",
        "prefix source_id",
        "reject_null_in_keys",
        "reject_any_duplicate",
    ):
        for function in (
            module.bind_duplicate_class_legacy_token,
            module.bind_manifest_mode_legacy_token,
        ):
            with pytest.raises(PrimitiveExecutionError) as raised:
                function(token)

            assert (
                raised.value.failure_code
                is A7FailureCode.PARAMETER_SCHEMA_FAILURE
            )


def test_module_does_not_define_generic_parameter_validation_or_execution() -> None:
    module = _module()

    prohibited = (
        "validate_parameter",
        "execute",
        "dispatch",
        "field_reference",
        "group",
        "join",
        "resource",
        "reconciliation",
    )

    assert all(
        token not in name.lower()
        for token in prohibited
        for name in module.__all__
    )
