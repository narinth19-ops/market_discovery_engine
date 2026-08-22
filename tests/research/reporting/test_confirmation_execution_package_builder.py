from __future__ import annotations


def test_confirmation_execution_package_builder_exists() -> None:
    from src.research.reporting.confirmation_execution_package_builder import (
        ConfirmationExecutionPackageBuilder,
    )

    assert ConfirmationExecutionPackageBuilder is not None


def test_confirmation_execution_package_builder_builds_package() -> None:
    from src.research.reporting.confirmation_execution_package import (
        ConfirmationExecutionPackage,
    )
    from src.research.reporting.confirmation_execution_package_builder import (
        ConfirmationExecutionPackageBuilder,
    )
    from src.research.reporting.confirmation_execution_boundary import (
        ConfirmationExecutionBoundary,
    )
    from src.research.reporting.confirmation_execution_runtime import (
        ConfirmationExecutionRuntime,
    )

    result = ConfirmationExecutionRuntime().execute(
        candidate_manifest_identity="sha256:" + "1" * 64,
        execution_contract_identity="sha256:" + "2" * 64,
        future_input_identity="sha256:" + "3" * 64,
    )

    boundary = ConfirmationExecutionBoundary(
        candidate_manifest_identity=(
            result.candidate_manifest_identity
        ),
        execution_contract_identity=(
            result.execution_contract_identity
        ),
        future_input_identity=(
            result.future_input_identity
        ),
        result_identity=result.result_identity,
    )

    package = ConfirmationExecutionPackageBuilder().build(
        result=result,
        boundary=boundary,
    )

    assert isinstance(
        package,
        ConfirmationExecutionPackage,
    )

    assert package.execution_identity == (
        result.execution_identity
    )

    assert package.execution_boundary_identity == (
        boundary.boundary_identity
    )


def test_confirmation_execution_package_builder_rejects_invalid_result() -> None:
    from src.research.reporting.confirmation_execution_package_builder import (
        ConfirmationExecutionPackageBuilder,
    )
    from src.research.reporting.confirmation_execution_boundary import (
        ConfirmationExecutionBoundary,
    )

    boundary = ConfirmationExecutionBoundary(
        candidate_manifest_identity="sha256:" + "1" * 64,
        execution_contract_identity="sha256:" + "2" * 64,
        future_input_identity="sha256:" + "3" * 64,
        result_identity="sha256:" + "4" * 64,
    )

    try:
        ConfirmationExecutionPackageBuilder().build(
            result=object(),
            boundary=boundary,
        )
    except TypeError:
        return

    raise AssertionError(
        "builder must reject invalid result"
    )


def test_confirmation_execution_package_builder_rejects_invalid_boundary() -> None:
    from src.research.reporting.confirmation_execution_package_builder import (
        ConfirmationExecutionPackageBuilder,
    )
    from src.research.reporting.confirmation_execution_runtime import (
        ConfirmationExecutionRuntime,
    )

    result = ConfirmationExecutionRuntime().execute(
        candidate_manifest_identity="sha256:" + "1" * 64,
        execution_contract_identity="sha256:" + "2" * 64,
        future_input_identity="sha256:" + "3" * 64,
    )

    try:
        ConfirmationExecutionPackageBuilder().build(
            result=result,
            boundary=object(),
        )
    except TypeError:
        return

    raise AssertionError(
        "builder must reject invalid boundary"
    )


def test_confirmation_execution_package_builder_enforces_identity_verification(
    monkeypatch,
) -> None:
    from src.research.reporting.confirmation_execution_package_builder import (
        ConfirmationExecutionPackageBuilder,
    )
    from src.research.reporting.confirmation_execution_boundary import (
        ConfirmationExecutionBoundary,
    )
    from src.research.reporting.confirmation_execution_runtime import (
        ConfirmationExecutionRuntime,
    )

    called = False

    def fake_verify(**kwargs):
        nonlocal called
        called = True
        return kwargs["package_identity"]

    monkeypatch.setattr(
        "src.research.reporting.confirmation_execution_package_builder.verify_confirmation_execution_package_identity",
        fake_verify,
    )

    result = ConfirmationExecutionRuntime().execute(
        candidate_manifest_identity="sha256:" + "1" * 64,
        execution_contract_identity="sha256:" + "2" * 64,
        future_input_identity="sha256:" + "3" * 64,
    )

    boundary = ConfirmationExecutionBoundary(
        candidate_manifest_identity=(
            result.candidate_manifest_identity
        ),
        execution_contract_identity=(
            result.execution_contract_identity
        ),
        future_input_identity=(
            result.future_input_identity
        ),
        result_identity=result.result_identity,
    )

    ConfirmationExecutionPackageBuilder().build(
        result=result,
        boundary=boundary,
    )

    assert called is True
