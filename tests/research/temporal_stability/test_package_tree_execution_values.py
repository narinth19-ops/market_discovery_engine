"""RED contract for immutable A7 package-tree execution values."""

from dataclasses import FrozenInstanceError
import hashlib

import pytest

from src.research.temporal_stability.package_tree_execution_values import (
    PackageTreeValue,
)
from src.research.temporal_stability.runtime_observations import (
    PackageTreeEntry,
)


def _entry(path: str, payload: bytes) -> PackageTreeEntry:
    return PackageTreeEntry(
        relative_path=path,
        byte_count=len(payload),
        sha256=hashlib.sha256(payload).hexdigest(),
        content_bytes=payload,
    )


def test_package_tree_execution_value_boundary_exists() -> None:
    assert PackageTreeValue is not None


def test_package_tree_preserves_exact_upstream_order() -> None:
    later = _entry("z.csv", b"z")
    earlier = _entry("a.csv", b"a")

    value = PackageTreeValue((later, earlier))

    assert value.entries == (later, earlier)
    assert value.entries[0] is later
    assert value.entries[1] is earlier


def test_package_tree_requires_exact_tuple() -> None:
    entry = _entry("a.csv", b"a")

    with pytest.raises(TypeError):
        PackageTreeValue([entry])


def test_package_tree_requires_exact_entry_carriers() -> None:
    with pytest.raises(TypeError):
        PackageTreeValue((object(),))


def test_package_tree_rejects_duplicate_relative_paths() -> None:
    first = _entry("a.csv", b"a")
    second = _entry("a.csv", b"b")

    with pytest.raises(ValueError):
        PackageTreeValue((first, second))


def test_package_tree_is_deeply_immutable() -> None:
    value = PackageTreeValue((_entry("a.csv", b"a"),))

    with pytest.raises(FrozenInstanceError):
        value.entries = ()


def test_package_tree_does_not_rehash_or_touch_filesystem(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    entry = _entry("a.csv", b"a")

    def forbidden(*args: object, **kwargs: object) -> object:
        raise AssertionError("A7 package-tree projection must not reacquire evidence")

    monkeypatch.setattr(hashlib, "sha256", forbidden)

    value = PackageTreeValue((entry,))

    assert value.entries == (entry,)
