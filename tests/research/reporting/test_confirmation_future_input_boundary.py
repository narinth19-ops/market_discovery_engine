import importlib


MODULE = (
    "src.research.reporting.confirmation_future_input_boundary"
)


def test_confirmation_future_input_boundary_module_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "compute_confirmation_future_input_identity",
    )


def test_future_input_identity_is_deterministic() -> None:
    module = importlib.import_module(MODULE)

    first = module.compute_confirmation_future_input_identity(
        future_manifest_identity=(
            "sha256:" + "1" * 64
        ),
        source_identity=(
            "sha256:" + "2" * 64
        ),
    )

    second = module.compute_confirmation_future_input_identity(
        future_manifest_identity=(
            "sha256:" + "1" * 64
        ),
        source_identity=(
            "sha256:" + "2" * 64
        ),
    )

    assert first == second


def test_future_input_identity_changes_when_manifest_changes() -> None:
    module = importlib.import_module(MODULE)

    first = module.compute_confirmation_future_input_identity(
        future_manifest_identity=(
            "sha256:" + "1" * 64
        ),
        source_identity=(
            "sha256:" + "2" * 64
        ),
    )

    changed = module.compute_confirmation_future_input_identity(
        future_manifest_identity=(
            "sha256:" + "3" * 64
        ),
        source_identity=(
            "sha256:" + "2" * 64
        ),
    )

    assert first != changed


def test_confirmation_future_input_boundary_rejects_invalid_identity() -> None:
    module = importlib.import_module(MODULE)

    import pytest

    with pytest.raises(ValueError):
        module.compute_confirmation_future_input_identity(
            future_manifest_identity="invalid",
            source_identity=(
                "sha256:" + "2" * 64
            ),
        )
