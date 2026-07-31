from __future__ import annotations

import ctypes
import errno
import hashlib
import os
import shutil
import stat
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO, Mapping

from src.research.analysis.publication_package_contract import (
    ARTIFACT_SPECIFICATIONS,
)
from src.research.analysis.publication_package_domain import (
    ImmutablePublicationPackage,
)
from src.research.analysis.publication_package_verifier import (
    verify_publication_package,
)


_MANIFEST_NAME = "manifest.json"
_SHA256_PREFIX = "sha256:"
_DIGEST_LENGTH = 64
_READ_CHUNK_SIZE = 1024 * 1024


def _require_sha256(value: str, field_name: str) -> str:
    if not isinstance(value, str) or not value.startswith(_SHA256_PREFIX):
        raise ValueError(f"{field_name} must use sha256")
    digest = value.removeprefix(_SHA256_PREFIX)
    if (
        len(digest) != _DIGEST_LENGTH
        or any(character not in "0123456789abcdef" for character in digest)
    ):
        raise ValueError(f"{field_name} has invalid digest")
    return digest


class UnsupportedPlatformError(RuntimeError):
    """The host cannot provide a required publication guarantee."""


class PublicationCollisionError(FileExistsError):
    """The canonical destination exists but is not byte-identical."""


class IndeterminatePublicationError(ValueError):
    """Promotion occurred but final durability or verification failed."""


@dataclass(frozen=True)
class PublishedPublicationPackage:
    destination: Path
    publication_aggregate_identity: str
    manifest_identity: str
    artifact_count: int
    created: bool
    idempotent: bool
    verified: bool

    def __post_init__(self) -> None:
        if not isinstance(self.destination, Path):
            raise ValueError("destination must be a Path")
        _require_sha256(
            self.publication_aggregate_identity,
            "publication_aggregate_identity",
        )
        manifest_digest = _require_sha256(
            self.manifest_identity,
            "manifest_identity",
        )
        if (
            isinstance(self.artifact_count, bool)
            or not isinstance(self.artifact_count, int)
            or self.artifact_count != len(ARTIFACT_SPECIFICATIONS)
        ):
            raise ValueError("artifact count does not match contract")
        if not isinstance(self.created, bool) or not isinstance(
            self.idempotent, bool
        ):
            raise ValueError("publication outcomes must be booleans")
        if self.created == self.idempotent:
            raise ValueError("exactly one publication outcome is required")
        if self.verified is not True:
            raise ValueError("published result must be verified")
        if self.destination.name != (
            f"publication-package-{manifest_digest}"
        ):
            raise ValueError("destination is not canonical")
        if not self.destination.exists():
            raise ValueError("published destination does not exist")


def _canonical_final_name(package: ImmutablePublicationPackage) -> str:
    digest = _require_sha256(
        package.manifest.manifest_identity,
        "manifest_identity",
    )
    name = f"publication-package-{digest}"
    if Path(name).name != name or len(Path(name).parts) != 1:
        raise ValueError("canonical publication name is unsafe")
    return name


def _expected_inventory(
    package: ImmutablePublicationPackage,
) -> tuple[dict[str, bytes], dict[str, str]]:
    expected_names = tuple(
        specification.logical_name
        for specification in ARTIFACT_SPECIFICATIONS
    )
    package_names = tuple(
        artifact.logical_name for artifact in package.artifacts
    )
    if package_names != expected_names:
        raise ValueError("package artifact inventory differs from contract")
    contents = {
        artifact.logical_name: artifact.content
        for artifact in package.artifacts
    }
    contents[_MANIFEST_NAME] = package.manifest_json
    hashes = {
        artifact.logical_name: artifact.sha256
        for artifact in package.artifacts
    }
    hashes[_MANIFEST_NAME] = (
        f"{_SHA256_PREFIX}"
        f"{hashlib.sha256(package.manifest_json).hexdigest()}"
    )
    return contents, hashes


def _validate_destination_parent(destination_parent: Path) -> None:
    if not isinstance(destination_parent, Path):
        raise TypeError("destination_parent must be a Path")
    try:
        metadata = destination_parent.lstat()
    except FileNotFoundError:
        raise FileNotFoundError(
            f"destination parent does not exist: {destination_parent}"
        ) from None
    if stat.S_ISLNK(metadata.st_mode):
        raise ValueError("destination parent must not be a symlink")
    if not stat.S_ISDIR(metadata.st_mode):
        raise NotADirectoryError(
            f"destination parent is not a directory: {destination_parent}"
        )


def _inspect_destination(path: Path) -> os.stat_result | None:
    try:
        return path.lstat()
    except FileNotFoundError:
        return None


def _hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(
            lambda: source.read(_READ_CHUNK_SIZE),
            b"",
        ):
            digest.update(chunk)
    return f"{_SHA256_PREFIX}{digest.hexdigest()}"


def _bytes_equal(path: Path, expected: bytes) -> bool:
    if path.stat().st_size != len(expected):
        return False
    offset = 0
    with path.open("rb") as source:
        while True:
            chunk = source.read(_READ_CHUNK_SIZE)
            if not chunk:
                return offset == len(expected)
            upper = offset + len(chunk)
            if chunk != expected[offset:upper]:
                return False
            offset = upper


def _verify_directory(
    path: Path,
    expected: Mapping[str, bytes],
    expected_hashes: Mapping[str, str],
) -> None:
    metadata = _inspect_destination(path)
    if metadata is None:
        raise FileNotFoundError(f"publication directory is missing: {path}")
    if stat.S_ISLNK(metadata.st_mode) or not stat.S_ISDIR(metadata.st_mode):
        raise ValueError("publication destination must be a real directory")

    observed: dict[str, os.DirEntry[str]] = {}
    with os.scandir(path) as entries:
        for entry in entries:
            if entry.name in observed:
                raise ValueError("duplicate filesystem entry")
            observed[entry.name] = entry
    if frozenset(observed) != frozenset(expected):
        raise ValueError("publication directory inventory mismatch")

    for name, expected_bytes in expected.items():
        entry = observed[name]
        entry_metadata = entry.stat(follow_symlinks=False)
        if (
            entry.is_symlink()
            or not stat.S_ISREG(entry_metadata.st_mode)
        ):
            raise ValueError(f"publication entry is not regular: {name}")
        artifact_path = path / name
        if entry_metadata.st_size != len(expected_bytes):
            raise ValueError(f"publication byte count mismatch: {name}")
        observed_hash = _hash_file(artifact_path)
        if observed_hash != expected_hashes[name]:
            raise ValueError(f"publication hash mismatch: {name}")
        if not _bytes_equal(artifact_path, expected_bytes):
            raise ValueError(f"publication byte mismatch: {name}")


def _fsync_file(handle: BinaryIO, path: Path) -> None:
    try:
        os.fsync(handle.fileno())
    except OSError as error:
        raise OSError(f"file fsync failed for {path}: {error}") from error


def _write_file(path: Path, content: bytes) -> None:
    with path.open("xb") as output:
        output.write(content)
        output.flush()
        _fsync_file(output, path)


def _fsync_directory(path: Path) -> None:
    flags = os.O_RDONLY
    directory_flag = getattr(os, "O_DIRECTORY", 0)
    no_follow_flag = getattr(os, "O_NOFOLLOW", 0)
    flags |= directory_flag | no_follow_flag
    try:
        descriptor = os.open(path, flags)
    except OSError as error:
        if error.errno in {
            errno.EBADF,
            errno.EINVAL,
            errno.ENOSYS,
            getattr(errno, "ENOTSUP", errno.EINVAL),
            getattr(errno, "EOPNOTSUPP", errno.EINVAL),
        }:
            raise UnsupportedPlatformError(
                f"directory fsync unsupported for {path}: {error}"
            ) from error
        raise
    try:
        try:
            os.fsync(descriptor)
        except OSError as error:
            if error.errno in {
                errno.EBADF,
                errno.EINVAL,
                getattr(errno, "ENOTSUP", errno.EINVAL),
                getattr(errno, "EOPNOTSUPP", errno.EINVAL),
            }:
                raise UnsupportedPlatformError(
                    f"directory fsync unsupported for {path}: {error}"
                ) from error
            raise OSError(
                f"directory fsync failed for {path}: {error}"
            ) from error
    finally:
        os.close(descriptor)


def _create_staging_directory(parent: Path, final_name: str) -> Path:
    return Path(
        tempfile.mkdtemp(
            prefix=f".{final_name}.",
            dir=parent,
        )
    )


def _darwin_promote_no_clobber(source: Path, destination: Path) -> None:
    rename_exclusive = 0x00000004
    libc = ctypes.CDLL(None, use_errno=True)
    rename = getattr(libc, "renamex_np", None)
    if rename is None:
        raise UnsupportedPlatformError(
            "no-clobber directory promotion is unavailable"
        )
    rename.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_uint]
    rename.restype = ctypes.c_int
    result = rename(
        os.fsencode(source),
        os.fsencode(destination),
        rename_exclusive,
    )
    if result == 0:
        return
    error_number = ctypes.get_errno()
    if error_number in {errno.EEXIST, errno.ENOTEMPTY}:
        raise FileExistsError(
            error_number,
            os.strerror(error_number),
            destination,
        )
    if error_number in {
        errno.ENOSYS,
        errno.EINVAL,
        getattr(errno, "ENOTSUP", errno.EINVAL),
        getattr(errno, "EOPNOTSUPP", errno.EINVAL),
    }:
        raise UnsupportedPlatformError(
            "no-clobber directory promotion is unsupported"
        )
    raise OSError(
        error_number,
        os.strerror(error_number),
        destination,
    )


def _linux_promote_no_clobber(source: Path, destination: Path) -> None:
    at_fdcwd = -100
    rename_noreplace = 1
    libc = ctypes.CDLL(None, use_errno=True)
    rename = getattr(libc, "renameat2", None)
    if rename is None:
        raise UnsupportedPlatformError(
            "no-clobber directory promotion is unavailable"
        )
    rename.argtypes = [
        ctypes.c_int,
        ctypes.c_char_p,
        ctypes.c_int,
        ctypes.c_char_p,
        ctypes.c_uint,
    ]
    rename.restype = ctypes.c_int
    result = rename(
        at_fdcwd,
        os.fsencode(source),
        at_fdcwd,
        os.fsencode(destination),
        rename_noreplace,
    )
    if result == 0:
        return
    error_number = ctypes.get_errno()
    if error_number in {errno.EEXIST, errno.ENOTEMPTY}:
        raise FileExistsError(
            error_number,
            os.strerror(error_number),
            destination,
        )
    if error_number in {
        errno.ENOSYS,
        errno.EINVAL,
        getattr(errno, "ENOTSUP", errno.EINVAL),
        getattr(errno, "EOPNOTSUPP", errno.EINVAL),
    }:
        raise UnsupportedPlatformError(
            "no-clobber directory promotion is unsupported"
        )
    raise OSError(
        error_number,
        os.strerror(error_number),
        destination,
    )


def _promote_no_clobber(source: Path, destination: Path) -> None:
    if sys.platform == "darwin":
        _darwin_promote_no_clobber(source, destination)
        return
    if sys.platform.startswith("linux"):
        _linux_promote_no_clobber(source, destination)
        return
    raise UnsupportedPlatformError(
        f"no-clobber directory promotion unsupported on {sys.platform}"
    )


def _cleanup_staging(path: Path) -> None:
    shutil.rmtree(path)


def _result(
    *,
    package: ImmutablePublicationPackage,
    destination: Path,
    created: bool,
) -> PublishedPublicationPackage:
    return PublishedPublicationPackage(
        destination=destination,
        publication_aggregate_identity=(
            package.manifest.publication_aggregate_identity
        ),
        manifest_identity=package.manifest.manifest_identity,
        artifact_count=len(ARTIFACT_SPECIFICATIONS),
        created=created,
        idempotent=not created,
        verified=True,
    )


def _verify_existing_or_raise(
    *,
    destination: Path,
    expected: Mapping[str, bytes],
    expected_hashes: Mapping[str, str],
) -> None:
    metadata = _inspect_destination(destination)
    if metadata is None:
        raise FileNotFoundError(
            f"publication destination is missing: {destination}"
        )
    if stat.S_ISLNK(metadata.st_mode):
        raise PublicationCollisionError(
            f"publication destination is a symlink: {destination}"
        )
    if not stat.S_ISDIR(metadata.st_mode):
        raise PublicationCollisionError(
            f"publication destination is not a directory: {destination}"
        )
    try:
        _verify_directory(destination, expected, expected_hashes)
    except (OSError, ValueError) as error:
        raise PublicationCollisionError(
            f"conflicting publication destination: {destination}"
        ) from error


def publish_publication_package(
    package: ImmutablePublicationPackage,
    destination_parent: Path,
) -> PublishedPublicationPackage:
    if not isinstance(package, ImmutablePublicationPackage):
        raise TypeError("package must be an ImmutablePublicationPackage")
    verify_publication_package(package)
    _validate_destination_parent(destination_parent)

    final_name = _canonical_final_name(package)
    destination = destination_parent / final_name
    if destination.parent != destination_parent:
        raise ValueError("publication destination escapes its parent")
    expected, expected_hashes = _expected_inventory(package)

    if _inspect_destination(destination) is not None:
        _verify_existing_or_raise(
            destination=destination,
            expected=expected,
            expected_hashes=expected_hashes,
        )
        return _result(
            package=package,
            destination=destination,
            created=False,
        )

    staging: Path | None = None
    promoted = False
    try:
        staging = _create_staging_directory(
            destination_parent,
            final_name,
        )
        for specification in ARTIFACT_SPECIFICATIONS:
            _write_file(
                staging / specification.logical_name,
                expected[specification.logical_name],
            )
        _write_file(staging / _MANIFEST_NAME, expected[_MANIFEST_NAME])
        _verify_directory(staging, expected, expected_hashes)
        _fsync_directory(staging)

        if _inspect_destination(destination) is not None:
            _verify_existing_or_raise(
                destination=destination,
                expected=expected,
                expected_hashes=expected_hashes,
            )
            _cleanup_staging(staging)
            staging = None
            return _result(
                package=package,
                destination=destination,
                created=False,
            )
        try:
            _promote_no_clobber(staging, destination)
            promoted = True
        except FileExistsError:
            _verify_existing_or_raise(
                destination=destination,
                expected=expected,
                expected_hashes=expected_hashes,
            )
            _cleanup_staging(staging)
            staging = None
            return _result(
                package=package,
                destination=destination,
                created=False,
            )

        try:
            _fsync_directory(destination_parent)
        except BaseException as error:
            raise IndeterminatePublicationError(
                f"parent fsync failed after promotion: {error}"
            ) from error
        try:
            _verify_directory(destination, expected, expected_hashes)
            if _inspect_destination(destination) is None:
                raise FileNotFoundError(
                    f"published destination disappeared: {destination}"
                )
        except BaseException as error:
            raise IndeterminatePublicationError(
                f"post-promotion verification failed: {error}"
            ) from error
        return _result(
            package=package,
            destination=destination,
            created=True,
        )
    except BaseException as primary:
        if not promoted and staging is not None and staging.exists():
            try:
                _cleanup_staging(staging)
            except BaseException as cleanup:
                raise ExceptionGroup(
                    f"publication failed and cleanup failed for {staging}",
                    [primary, cleanup],
                ) from primary
        raise
