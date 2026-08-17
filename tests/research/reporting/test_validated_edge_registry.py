from src.research.reporting.validated_edge_registry import (
    ValidatedEdgeRegistry,
)


def test_registry_supports_multiple_edges() -> None:
    edges = (
        "sha256:" + "a" * 64,
        "sha256:" + "b" * 64,
    )

    registry = ValidatedEdgeRegistry(
        edges=edges,
    )

    assert registry.count == 2
    assert registry.edges is edges


def test_registry_identity_is_deterministic() -> None:
    edges = (
        "sha256:" + "a" * 64,
        "sha256:" + "b" * 64,
    )

    first = ValidatedEdgeRegistry(
        edges=edges,
    )
    second = ValidatedEdgeRegistry(
        edges=edges,
    )

    assert (
        first.registry_identity
        ==
        second.registry_identity
    )


def test_registry_identity_is_order_independent() -> None:
    first = ValidatedEdgeRegistry(
        edges=(
            "sha256:" + "a" * 64,
            "sha256:" + "b" * 64,
        )
    )

    second = ValidatedEdgeRegistry(
        edges=(
            "sha256:" + "b" * 64,
            "sha256:" + "a" * 64,
        )
    )

    assert (
        first.registry_identity
        ==
        second.registry_identity
    )


import pytest


def test_registry_rejects_invalid_edge_identity() -> None:
    with pytest.raises(ValueError):
        ValidatedEdgeRegistry(
            edges=(
                "invalid-edge",
            )
        )
