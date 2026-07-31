from __future__ import annotations

import ast
import ctypes
import errno
import inspect
import os
import stat
import sys
from dataclasses import FrozenInstanceError, replace
from pathlib import Path
from typing import Callable

import pytest

from src.research.analysis.publication_package_builder import (
    PublicationPackageBuilder,
)
from src.research.analysis.publication_package_contract import (
    ARTIFACT_SPECIFICATIONS,
)
from src.research.analysis.publication_package_domain import (
    ImmutablePublicationPackage,
)
from src.research.analysis.publication_filesystem_publisher import (
    PublishedPublicationPackage,
    UnsupportedPlatformError,
    publish_publication_package,
)
from tests.research.analysis.test_publication_package_builder import (
    _serialized,
)


MANIFEST_NAME = "manifest.json"
STAGING_PREFIX = ".publication-package-"


@pytest.fixture(autouse=True)
def _restore_ctypes_errno():
    original = ctypes.get_errno()
    try:
        yield
    finally:
        ctypes.set_errno(original)


def _package() -> ImmutablePublicationPackage:
    return PublicationPackageBuilder().build(_serialized())


def _final_name(package: ImmutablePublicationPackage) -> str:
    return (
        "publication-package-"
        f"{package.manifest.manifest_identity.removeprefix('sha256:')}"
    )


def _published_directory(
    parent: Path,
    package: ImmutablePublicationPackage,
) -> Path:
    return parent / _final_name(package)


def _expected_files(
    package: ImmutablePublicationPackage,
) -> dict[str, bytes]:
    return {
        **{
            artifact.logical_name: artifact.content
            for artifact in package.artifacts
        },
        MANIFEST_NAME: package.manifest_json,
    }


def _write_existing_package(
    parent: Path,
    package: ImmutablePublicationPackage,
    *,
    transform: Callable[[dict[str, bytes]], dict[str, bytes]]
    | None = None,
) -> Path:
    destination = _published_directory(parent, package)
    destination.mkdir()
    files = _expected_files(package)
    if transform is not None:
        files = transform(dict(files))
    for name, content in files.items():
        (destination / name).write_bytes(content)
    return destination


def _staging_directories(parent: Path) -> tuple[Path, ...]:
    return tuple(
        path
        for path in parent.iterdir()
        if path.name.startswith(STAGING_PREFIX)
    )


def _assert_exact_package(
    destination: Path,
    package: ImmutablePublicationPackage,
) -> None:
    expected = _expected_files(package)
    assert {path.name for path in destination.iterdir()} == set(expected)
    for name, content in expected.items():
        path = destination / name
        assert path.is_file()
        assert not path.is_symlink()
        assert path.read_bytes() == content


def _module():
    return sys.modules[
        "src.research.analysis.publication_filesystem_publisher"
    ]


def test_public_api_exists() -> None:
    assert callable(publish_publication_package)
    assert inspect.isclass(PublishedPublicationPackage)
    assert issubclass(UnsupportedPlatformError, Exception)


def test_successful_publication_writes_exact_complete_package(
    tmp_path: Path,
) -> None:
    package = _package()
    result = publish_publication_package(package, tmp_path)
    destination = _published_directory(tmp_path, package)

    assert result.destination == destination
    assert destination.exists()
    _assert_exact_package(destination, package)
    assert not _staging_directories(tmp_path)


def test_canonical_directory_name_uses_manifest_identity(
    tmp_path: Path,
) -> None:
    package = _package()
    result = publish_publication_package(package, tmp_path)

    assert result.destination.name == _final_name(package)
    assert package.manifest.publication_aggregate_identity not in (
        result.destination.name
    )


def test_result_contract_is_frozen_and_complete(tmp_path: Path) -> None:
    package = _package()
    result = publish_publication_package(package, tmp_path)

    assert result.publication_aggregate_identity == (
        package.manifest.publication_aggregate_identity
    )
    assert result.manifest_identity == package.manifest.manifest_identity
    assert result.artifact_count == len(ARTIFACT_SPECIFICATIONS)
    assert result.created is True
    assert result.idempotent is False
    assert result.created ^ result.idempotent
    assert result.verified is True
    assert result.destination.exists()
    with pytest.raises(FrozenInstanceError):
        result.created = False  # type: ignore[misc]


@pytest.mark.parametrize(
    "changes",
    (
        {"created": 1},
        {"idempotent": 0},
        {"artifact_count": True},
        {"publication_aggregate_identity": "invalid"},
        {"manifest_identity": "invalid"},
    ),
)
def test_result_rejects_invalid_field_types_and_identities(
    tmp_path: Path,
    changes: dict[str, object],
) -> None:
    package = _package()
    destination = _write_existing_package(tmp_path, package)
    values = {
        "destination": destination,
        "publication_aggregate_identity": (
            package.manifest.publication_aggregate_identity
        ),
        "manifest_identity": package.manifest.manifest_identity,
        "artifact_count": len(ARTIFACT_SPECIFICATIONS),
        "created": True,
        "idempotent": False,
        "verified": True,
    }
    values.update(changes)
    with pytest.raises(ValueError):
        PublishedPublicationPackage(**values)


def test_result_destination_name_must_match_manifest_identity(
    tmp_path: Path,
) -> None:
    package = _package()
    wrong = tmp_path / ("publication-package-" + "0" * 64)
    wrong.mkdir()
    with pytest.raises(ValueError, match="canonical"):
        PublishedPublicationPackage(
            destination=wrong,
            publication_aggregate_identity=(
                package.manifest.publication_aggregate_identity
            ),
            manifest_identity=package.manifest.manifest_identity,
            artifact_count=len(ARTIFACT_SPECIFICATIONS),
            created=True,
            idempotent=False,
            verified=True,
        )


def test_verification_precedes_all_filesystem_mutation(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    package = _package()
    before = tuple(tmp_path.iterdir())
    calls = 0

    def reject(value):
        nonlocal calls
        calls += 1
        assert value is package
        raise ValueError("invalid package")

    monkeypatch.setattr(_module(), "verify_publication_package", reject)
    with pytest.raises(ValueError, match="invalid package"):
        publish_publication_package(package, tmp_path)

    assert calls == 1
    assert tuple(tmp_path.iterdir()) == before


def test_corrupt_package_leaves_parent_unchanged(tmp_path: Path) -> None:
    package = _package()
    object.__setattr__(package.artifacts[0], "content", b"corrupt\n")
    marker = tmp_path / "marker"
    marker.write_bytes(b"unchanged")

    with pytest.raises(ValueError):
        publish_publication_package(package, tmp_path)

    assert tuple(path.name for path in tmp_path.iterdir()) == ("marker",)
    assert marker.read_bytes() == b"unchanged"


def test_destination_parent_requires_path(tmp_path: Path) -> None:
    with pytest.raises((TypeError, ValueError)):
        publish_publication_package(
            _package(),
            str(tmp_path),  # type: ignore[arg-type]
        )


def test_destination_parent_must_exist_and_is_never_created(
    tmp_path: Path,
) -> None:
    missing = tmp_path / "missing"
    with pytest.raises((FileNotFoundError, ValueError)):
        publish_publication_package(_package(), missing)
    assert not missing.exists()


def test_destination_parent_must_be_directory(tmp_path: Path) -> None:
    target = tmp_path / "file"
    target.write_bytes(b"x")
    with pytest.raises((NotADirectoryError, ValueError)):
        publish_publication_package(_package(), target)


def test_destination_parent_symlink_is_rejected(tmp_path: Path) -> None:
    actual = tmp_path / "actual"
    actual.mkdir()
    link = tmp_path / "link"
    link.symlink_to(actual, target_is_directory=True)
    with pytest.raises(ValueError, match="symlink"):
        publish_publication_package(_package(), link)
    assert not tuple(actual.iterdir())


def test_canonical_destination_is_direct_child(tmp_path: Path) -> None:
    result = publish_publication_package(_package(), tmp_path)
    assert result.destination.parent == tmp_path
    assert len(result.destination.relative_to(tmp_path).parts) == 1


@pytest.mark.parametrize(
    "identity",
    (
        "sha256:../" + "a" * 61,
        "sha256:/" + "a" * 63,
        "sha256:" + "a" * 31 + "/" + "a" * 32,
    ),
)
def test_malformed_manifest_identity_cannot_escape_parent(
    tmp_path: Path,
    identity: str,
) -> None:
    package = _package()
    object.__setattr__(package.manifest, "manifest_identity", identity)
    with pytest.raises(ValueError):
        publish_publication_package(package, tmp_path)
    assert not tuple(tmp_path.iterdir())


def test_existing_final_symlink_is_rejected_without_following(
    tmp_path: Path,
) -> None:
    package = _package()
    external = tmp_path / "external"
    external.mkdir()
    marker = external / "marker"
    marker.write_bytes(b"safe")
    _published_directory(tmp_path, package).symlink_to(
        external, target_is_directory=True
    )

    with pytest.raises((FileExistsError, ValueError)):
        publish_publication_package(package, tmp_path)
    assert marker.read_bytes() == b"safe"


def test_output_names_come_only_from_frozen_contract(tmp_path: Path) -> None:
    package = _package()
    publish_publication_package(package, tmp_path)
    expected = {
        value.logical_name for value in ARTIFACT_SPECIFICATIONS
    } | {MANIFEST_NAME}
    assert {
        path.name
        for path in _published_directory(tmp_path, package).iterdir()
    } == expected


@pytest.mark.parametrize("entry_kind", ("symlink", "directory", "fifo"))
def test_nonregular_or_symlink_final_entry_is_rejected(
    tmp_path: Path,
    entry_kind: str,
) -> None:
    package = _package()
    destination = _write_existing_package(tmp_path, package)
    victim = destination / package.artifacts[0].logical_name
    victim.unlink()
    if entry_kind == "symlink":
        victim.symlink_to(destination / package.artifacts[1].logical_name)
    elif entry_kind == "directory":
        victim.mkdir()
    else:
        os.mkfifo(victim)
    with pytest.raises((FileExistsError, ValueError)):
        publish_publication_package(package, tmp_path)


def test_exact_inventory_has_no_temporary_or_undeclared_entries(
    tmp_path: Path,
) -> None:
    package = _package()
    result = publish_publication_package(package, tmp_path)
    assert len(tuple(result.destination.iterdir())) == (
        len(ARTIFACT_SPECIFICATIONS) + 1
    )
    assert not _staging_directories(tmp_path)


def test_all_artifact_and_manifest_bytes_are_preserved(
    tmp_path: Path,
) -> None:
    package = _package()
    result = publish_publication_package(package, tmp_path)
    for name, expected in _expected_files(package).items():
        assert (result.destination / name).read_bytes() == expected


def test_byte_equality_is_authoritative_not_hash_only(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    package = _package()
    _write_existing_package(
        tmp_path,
        package,
        transform=lambda files: {
            **files,
            package.artifacts[0].logical_name: b"different\n",
        },
    )
    monkeypatch.setattr(
        _module(),
        "_hash_file",
        lambda path: package.artifacts[0].sha256,
    )
    with pytest.raises((FileExistsError, ValueError)):
        publish_publication_package(package, tmp_path)


@pytest.mark.parametrize(
    "mutation",
    ("missing", "unexpected", "wrong_bytes"),
)
def test_staged_inventory_or_bytes_failure_prevents_promotion(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mutation: str,
) -> None:
    package = _package()
    original = _module()._verify_directory
    calls = 0

    def mutate_then_verify(path, expected, *args, **kwargs):
        nonlocal calls
        calls += 1
        if calls == 1:
            if mutation == "missing":
                (path / package.artifacts[0].logical_name).unlink()
            elif mutation == "unexpected":
                (path / "unexpected").write_bytes(b"x")
            else:
                (path / package.artifacts[0].logical_name).write_bytes(
                    b"wrong\n"
                )
        return original(path, expected, *args, **kwargs)

    monkeypatch.setattr(_module(), "_verify_directory", mutate_then_verify)
    with pytest.raises(ValueError):
        publish_publication_package(package, tmp_path)
    assert not _published_directory(tmp_path, package).exists()
    assert not _staging_directories(tmp_path)


def test_manifest_is_written_last_and_fsynced_before_directory(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    events: list[tuple[str, str]] = []
    original_write = _module()._write_file
    original_sync = _module()._fsync_directory

    def record_write(path, content):
        events.append(("write", path.name))
        return original_write(path, content)

    def record_sync(path):
        events.append(("dir_fsync", path.name))
        return original_sync(path)

    monkeypatch.setattr(_module(), "_write_file", record_write)
    monkeypatch.setattr(_module(), "_fsync_directory", record_sync)
    publish_publication_package(_package(), tmp_path)

    writes = [value for event, value in events if event == "write"]
    assert writes[:-1] == [
        value.logical_name for value in ARTIFACT_SPECIFICATIONS
    ]
    assert writes[-1] == MANIFEST_NAME
    assert events.index(("write", MANIFEST_NAME)) < next(
        index
        for index, event in enumerate(events)
        if event[0] == "dir_fsync"
    )


def test_staged_verification_precedes_promotion(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    events: list[str] = []
    original_verify = _module()._verify_directory
    original_promote = _module()._promote_no_clobber

    def verify(*args, **kwargs):
        events.append("verify")
        return original_verify(*args, **kwargs)

    def promote(*args, **kwargs):
        events.append("promote")
        return original_promote(*args, **kwargs)

    monkeypatch.setattr(_module(), "_verify_directory", verify)
    monkeypatch.setattr(_module(), "_promote_no_clobber", promote)
    publish_publication_package(_package(), tmp_path)
    assert events[:2] == ["verify", "promote"]


def test_every_output_file_is_fsynced(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    synced: list[str] = []
    original = _module()._fsync_file

    def record(handle, path):
        synced.append(path.name)
        return original(handle, path)

    monkeypatch.setattr(_module(), "_fsync_file", record)
    publish_publication_package(_package(), tmp_path)
    assert synced == [
        *(value.logical_name for value in ARTIFACT_SPECIFICATIONS),
        MANIFEST_NAME,
    ]


def test_staging_and_parent_directories_are_fsynced_in_order(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    synced: list[Path] = []
    original = _module()._fsync_directory

    def record(path):
        synced.append(path)
        return original(path)

    monkeypatch.setattr(_module(), "_fsync_directory", record)
    result = publish_publication_package(_package(), tmp_path)
    assert synced[0].parent == tmp_path
    assert synced[0] != result.destination
    assert synced[-1] == tmp_path


def test_file_fsync_failure_prevents_promotion_and_cleans_staging(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        _module(),
        "_fsync_file",
        lambda *args: (_ for _ in ()).throw(OSError("fsync failed")),
    )
    package = _package()
    with pytest.raises(OSError, match="fsync failed"):
        publish_publication_package(package, tmp_path)
    assert not _published_directory(tmp_path, package).exists()
    assert not _staging_directories(tmp_path)


def test_staging_directory_fsync_failure_prevents_promotion(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        _module(),
        "_fsync_directory",
        lambda *args: (_ for _ in ()).throw(OSError("directory fsync")),
    )
    package = _package()
    with pytest.raises(OSError, match="directory fsync"):
        publish_publication_package(package, tmp_path)
    assert not _published_directory(tmp_path, package).exists()


def test_parent_fsync_failure_is_indeterminate_and_preserves_final(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    package = _package()
    original = _module()._fsync_directory

    def fail_parent(path):
        if path == tmp_path:
            raise OSError("parent fsync")
        return original(path)

    monkeypatch.setattr(_module(), "_fsync_directory", fail_parent)
    with pytest.raises(Exception, match="parent fsync"):
        publish_publication_package(package, tmp_path)
    _assert_exact_package(_published_directory(tmp_path, package), package)


def test_unsupported_directory_fsync_fails_explicitly(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        _module(),
        "_fsync_directory",
        lambda path: (_ for _ in ()).throw(
            UnsupportedPlatformError("directory fsync unsupported")
        ),
    )
    with pytest.raises(UnsupportedPlatformError):
        publish_publication_package(_package(), tmp_path)


def test_directory_open_permission_failure_is_not_unsupported_platform(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        os,
        "open",
        lambda *args: (_ for _ in ()).throw(
            PermissionError(errno.EACCES, "denied")
        ),
    )
    with pytest.raises(PermissionError):
        _module()._fsync_directory(tmp_path)


def test_directory_fsync_uses_no_follow_when_available(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    if not hasattr(os, "O_NOFOLLOW"):
        pytest.fail("host must expose O_NOFOLLOW for this test")
    observed: list[int] = []
    original = os.open

    def record(path, flags):
        observed.append(flags)
        return original(path, flags)

    monkeypatch.setattr(os, "open", record)
    _module()._fsync_directory(tmp_path)
    assert observed[0] & os.O_NOFOLLOW


def test_exactly_one_staged_and_one_final_verification_pass(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    paths: list[Path] = []
    original = _module()._verify_directory

    def record(path, *args, **kwargs):
        paths.append(path)
        return original(path, *args, **kwargs)

    monkeypatch.setattr(_module(), "_verify_directory", record)
    package = _package()
    result = publish_publication_package(package, tmp_path)
    assert len(paths) == 2
    assert paths[0] != result.destination
    assert paths[1] == result.destination


def test_post_promotion_mismatch_raises_and_preserves_final(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    package = _package()
    original = _module()._verify_directory
    calls = 0

    def fail_final(path, *args, **kwargs):
        nonlocal calls
        calls += 1
        if calls == 2:
            raise ValueError("post-promotion mismatch")
        return original(path, *args, **kwargs)

    monkeypatch.setattr(_module(), "_verify_directory", fail_final)
    with pytest.raises(Exception, match="post-promotion mismatch"):
        publish_publication_package(package, tmp_path)
    assert _published_directory(tmp_path, package).exists()


def test_disappearing_final_destination_cannot_return_success(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    package = _package()
    original = _module()._verify_directory
    calls = 0

    def remove_final(path, *args, **kwargs):
        nonlocal calls
        calls += 1
        if calls == 2:
            for child in path.iterdir():
                child.unlink()
            path.rmdir()
        return original(path, *args, **kwargs)

    monkeypatch.setattr(_module(), "_verify_directory", remove_final)
    with pytest.raises((FileNotFoundError, ValueError)):
        publish_publication_package(package, tmp_path)


def test_identical_existing_package_is_idempotent_without_mutation(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    package = _package()
    destination = _write_existing_package(tmp_path, package)
    before = {
        path.name: (path.read_bytes(), path.stat().st_mtime_ns)
        for path in destination.iterdir()
    }
    monkeypatch.setattr(
        _module(),
        "_promote_no_clobber",
        lambda *args: pytest.fail("must not promote"),
    )
    monkeypatch.setattr(
        _module(),
        "_fsync_file",
        lambda *args: pytest.fail("must not fsync files"),
    )

    result = publish_publication_package(package, tmp_path)
    after = {
        path.name: (path.read_bytes(), path.stat().st_mtime_ns)
        for path in destination.iterdir()
    }
    assert result.created is False
    assert result.idempotent is True
    assert result.verified is True
    assert before == after
    assert not _staging_directories(tmp_path)


@pytest.mark.parametrize(
    "mutation",
    ("different", "missing", "extra"),
)
def test_conflicting_existing_directory_is_rejected_unchanged(
    tmp_path: Path,
    mutation: str,
) -> None:
    package = _package()

    def transform(files):
        if mutation == "different":
            files[package.artifacts[0].logical_name] = b"different\n"
        elif mutation == "missing":
            files.pop(package.artifacts[0].logical_name)
        else:
            files["extra"] = b"x"
        return files

    destination = _write_existing_package(
        tmp_path, package, transform=transform
    )
    before = {
        path.name: (
            path.read_bytes() if path.is_file() else b"",
            path.stat().st_mtime_ns,
        )
        for path in destination.iterdir()
    }
    with pytest.raises((FileExistsError, ValueError)):
        publish_publication_package(package, tmp_path)
    after = {
        path.name: (
            path.read_bytes() if path.is_file() else b"",
            path.stat().st_mtime_ns,
        )
        for path in destination.iterdir()
    }
    assert before == after


def test_unreadable_existing_directory_is_rejected_unchanged(
    tmp_path: Path,
) -> None:
    package = _package()
    destination = _write_existing_package(tmp_path, package)
    destination.chmod(0)
    try:
        with pytest.raises((PermissionError, FileExistsError, ValueError)):
            publish_publication_package(package, tmp_path)
    finally:
        destination.chmod(stat.S_IRWXU)


@pytest.mark.parametrize("kind", ("file", "symlink"))
def test_existing_nondirectory_collision_is_rejected(
    tmp_path: Path,
    kind: str,
) -> None:
    package = _package()
    destination = _published_directory(tmp_path, package)
    if kind == "file":
        destination.write_bytes(b"unchanged")
    else:
        target = tmp_path / "target"
        target.mkdir()
        destination.symlink_to(target, target_is_directory=True)
    with pytest.raises((FileExistsError, ValueError)):
        publish_publication_package(package, tmp_path)


def test_public_api_has_no_overwrite_or_replace_option() -> None:
    parameters = inspect.signature(publish_publication_package).parameters
    assert tuple(parameters) == ("package", "destination_parent")


def test_staging_directory_is_inside_destination_parent(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    observed: list[Path] = []
    original = _module()._create_staging_directory

    def record(parent, final_name):
        path = original(parent, final_name)
        observed.append(path)
        return path

    monkeypatch.setattr(_module(), "_create_staging_directory", record)
    publish_publication_package(_package(), tmp_path)
    assert len(observed) == 1
    assert observed[0].parent == tmp_path


def test_rename_failure_has_no_copy_fallback_and_cleans_staging(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    package = _package()
    monkeypatch.setattr(
        _module(),
        "_promote_no_clobber",
        lambda *args: (_ for _ in ()).throw(OSError("rename failed")),
    )
    with pytest.raises(OSError, match="rename failed"):
        publish_publication_package(package, tmp_path)
    assert not _published_directory(tmp_path, package).exists()
    assert not _staging_directories(tmp_path)


def test_unsupported_promotion_does_not_expose_final_bytes(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    package = _package()
    monkeypatch.setattr(
        _module(),
        "_promote_no_clobber",
        lambda *args: (_ for _ in ()).throw(
            UnsupportedPlatformError("no no-clobber rename")
        ),
    )
    with pytest.raises(UnsupportedPlatformError):
        publish_publication_package(package, tmp_path)
    assert not _published_directory(tmp_path, package).exists()


class _FakeNativeFunction:
    def __init__(self, result: int, error_number: int = 0) -> None:
        self.result = result
        self.error_number = error_number
        self.calls: list[tuple[object, ...]] = []
        self.argtypes = None
        self.restype = None

    def __call__(self, *args):
        self.calls.append(args)
        ctypes.set_errno(self.error_number)
        return self.result


class _FakeNativeLibrary:
    def __init__(self, name: str, function: _FakeNativeFunction) -> None:
        setattr(self, name, function)


@pytest.mark.parametrize(
    ("adapter", "native_name", "expected_flag"),
    (
        ("_darwin_promote_no_clobber", "renamex_np", 0x00000004),
        ("_linux_promote_no_clobber", "renameat2", 1),
    ),
)
def test_native_promotion_uses_encoded_paths_and_no_clobber_flag(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    adapter: str,
    native_name: str,
    expected_flag: int,
) -> None:
    function = _FakeNativeFunction(0)
    monkeypatch.setattr(
        ctypes,
        "CDLL",
        lambda *args, **kwargs: _FakeNativeLibrary(
            native_name, function
        ),
    )
    source = tmp_path / "source"
    destination = tmp_path / "destination"
    getattr(_module(), adapter)(source, destination)

    assert len(function.calls) == 1
    arguments = function.calls[0]
    assert os.fsencode(source) in arguments
    assert os.fsencode(destination) in arguments
    assert arguments[-1] == expected_flag
    assert function.argtypes is not None
    assert function.restype is ctypes.c_int


@pytest.mark.parametrize(
    ("adapter", "native_name"),
    (
        ("_darwin_promote_no_clobber", "renamex_np"),
        ("_linux_promote_no_clobber", "renameat2"),
    ),
)
@pytest.mark.parametrize("error_number", (errno.EEXIST, errno.ENOTEMPTY))
def test_native_existing_destination_errors_are_races(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    adapter: str,
    native_name: str,
    error_number: int,
) -> None:
    function = _FakeNativeFunction(-1, error_number)
    monkeypatch.setattr(
        ctypes,
        "CDLL",
        lambda *args, **kwargs: _FakeNativeLibrary(
            native_name, function
        ),
    )
    with pytest.raises(FileExistsError):
        getattr(_module(), adapter)(
            tmp_path / "source",
            tmp_path / "destination",
        )


@pytest.mark.parametrize(
    ("adapter", "native_name", "error_number"),
    (
        ("_darwin_promote_no_clobber", "renamex_np", errno.EINVAL),
        ("_darwin_promote_no_clobber", "renamex_np", errno.ENOSYS),
        ("_linux_promote_no_clobber", "renameat2", errno.EINVAL),
        ("_linux_promote_no_clobber", "renameat2", errno.ENOSYS),
    ),
)
def test_native_unsupported_semantics_fail_explicitly(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    adapter: str,
    native_name: str,
    error_number: int,
) -> None:
    function = _FakeNativeFunction(-1, error_number)
    monkeypatch.setattr(
        ctypes,
        "CDLL",
        lambda *args, **kwargs: _FakeNativeLibrary(
            native_name, function
        ),
    )
    with pytest.raises(UnsupportedPlatformError):
        getattr(_module(), adapter)(
            tmp_path / "source",
            tmp_path / "destination",
        )


@pytest.mark.parametrize(
    ("adapter", "native_name"),
    (
        ("_darwin_promote_no_clobber", "renamex_np"),
        ("_linux_promote_no_clobber", "renameat2"),
    ),
)
def test_native_permission_failure_remains_operational(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    adapter: str,
    native_name: str,
) -> None:
    function = _FakeNativeFunction(-1, errno.EACCES)
    monkeypatch.setattr(
        ctypes,
        "CDLL",
        lambda *args, **kwargs: _FakeNativeLibrary(
            native_name, function
        ),
    )
    with pytest.raises(PermissionError):
        getattr(_module(), adapter)(
            tmp_path / "source",
            tmp_path / "destination",
        )


def test_partial_write_failure_cleans_only_owned_staging(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    package = _package()
    unknown = tmp_path / f"{STAGING_PREFIX}unknown"
    unknown.mkdir()
    marker = unknown / "marker"
    marker.write_bytes(b"keep")
    existing = tmp_path / "unrelated"
    existing.write_bytes(b"keep")
    original = _module()._write_file
    calls = 0

    def fail(path, content):
        nonlocal calls
        calls += 1
        if calls == 2:
            raise OSError("partial write")
        return original(path, content)

    monkeypatch.setattr(_module(), "_write_file", fail)
    with pytest.raises(OSError, match="partial write"):
        publish_publication_package(package, tmp_path)
    assert marker.read_bytes() == b"keep"
    assert existing.read_bytes() == b"keep"
    assert tuple(_staging_directories(tmp_path)) == (unknown,)


def test_cleanup_failure_preserves_primary_error_and_owned_path(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        _module(),
        "_write_file",
        lambda *args: (_ for _ in ()).throw(OSError("primary write")),
    )
    monkeypatch.setattr(
        _module(),
        "_cleanup_staging",
        lambda path: (_ for _ in ()).throw(OSError(f"cleanup {path}")),
    )
    with pytest.raises(Exception) as captured:
        publish_publication_package(_package(), tmp_path)
    chain = (
        repr(captured.value)
        + repr(captured.value.__cause__)
        + repr(captured.value.__context__)
    )
    assert "primary write" in chain
    assert "cleanup" in chain
    assert STAGING_PREFIX in chain


def test_concurrent_identical_winner_returns_idempotent_success(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    package = _package()

    def lose(staging, destination):
        _write_existing_package(tmp_path, package)
        raise FileExistsError("lost race")

    monkeypatch.setattr(_module(), "_promote_no_clobber", lose)
    result = publish_publication_package(package, tmp_path)
    assert result.idempotent is True
    assert result.created is False
    _assert_exact_package(result.destination, package)
    assert not _staging_directories(tmp_path)


def test_identical_winner_during_promotion_recheck_is_idempotent(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    package = _package()
    original = _module()._inspect_destination
    calls = 0

    def winner_appears(path):
        nonlocal calls
        calls += 1
        if calls == 2:
            _write_existing_package(tmp_path, package)
        return original(path)

    monkeypatch.setattr(_module(), "_inspect_destination", winner_appears)
    monkeypatch.setattr(
        _module(),
        "_promote_no_clobber",
        lambda *args: pytest.fail("winner already exists"),
    )
    result = publish_publication_package(package, tmp_path)
    assert result.idempotent is True
    assert result.created is False
    assert not _staging_directories(tmp_path)


def test_concurrent_conflicting_winner_fails_unchanged(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    package = _package()

    def lose(staging, destination):
        _write_existing_package(
            tmp_path,
            package,
            transform=lambda files: {
                **files,
                package.artifacts[0].logical_name: b"winner\n",
            },
        )
        raise FileExistsError("lost race")

    monkeypatch.setattr(_module(), "_promote_no_clobber", lose)
    with pytest.raises((FileExistsError, ValueError)):
        publish_publication_package(package, tmp_path)
    assert (
        _published_directory(tmp_path, package)
        / package.artifacts[0].logical_name
    ).read_bytes() == b"winner\n"
    assert not _staging_directories(tmp_path)


def test_different_manifest_identities_publish_independently(
    tmp_path: Path,
) -> None:
    first = _package()
    second = _package()
    object.__setattr__(
        second.manifest,
        "manifest_identity",
        "sha256:" + "f" * 64,
    )
    monkey_module = _module()
    original = monkey_module.verify_publication_package
    monkey_module.verify_publication_package = lambda value: value
    try:
        first_result = publish_publication_package(first, tmp_path)
        second_result = publish_publication_package(second, tmp_path)
    finally:
        monkey_module.verify_publication_package = original
    assert first_result.destination != second_result.destination


def test_no_lock_file_is_created(tmp_path: Path) -> None:
    package = _package()
    publish_publication_package(package, tmp_path)
    assert not any(
        "lock" in path.name.lower()
        for path in tmp_path.rglob("*")
    )


@pytest.mark.parametrize("outcome", ("success", "idempotent", "failure"))
def test_package_is_never_mutated(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    outcome: str,
) -> None:
    package = _package()
    before = repr(package)
    if outcome == "idempotent":
        _write_existing_package(tmp_path, package)
    elif outcome == "failure":
        monkeypatch.setattr(
            _module(),
            "_write_file",
            lambda *args: (_ for _ in ()).throw(OSError("write")),
        )
    if outcome == "failure":
        with pytest.raises(OSError):
            publish_publication_package(package, tmp_path)
    else:
        publish_publication_package(package, tmp_path)
    assert repr(package) == before


def test_dependency_boundary_is_closed() -> None:
    source_path = Path(inspect.getsourcefile(_module()) or "")
    tree = ast.parse(source_path.read_text(encoding="utf-8"))
    imports = {
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, (ast.Import, ast.ImportFrom))
        for alias in node.names
    }
    forbidden = (
        "publication_package_builder",
        "publication_serializer",
        "publication_builder",
        "registry_",
        "reconciliation",
        "archive",
        "compression",
        "zipfile",
        "tarfile",
        "boto",
        "cloud",
        "cli",
        "runner",
    )
    assert not any(
        marker in imported
        for marker in forbidden
        for imported in imports
    )


def test_publisher_does_not_import_identity_calculators() -> None:
    source_path = Path(inspect.getsourcefile(_module()) or "")
    source = source_path.read_text(encoding="utf-8")
    assert "compute_manifest_identity" not in source
    assert "compute_publication_aggregate_identity" not in source
