"""Generation-2C canonical portfolio-feasibility publication boundary."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import tempfile

from .generation2c_portfolio_feasibility_result import (
    GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY,
    GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY,
    GENERATION2C_STRATEGY_IDS,
    GENERATION2C_TARGET_RISK_FRACTION,
    Generation2CPortfolioFeasibilityResult,
    _result_preimage,
    compute_generation2c_portfolio_feasibility_result_identity,
)
from .generation2c_portfolio_feasibility_runner import (
    Generation2CPortfolioFeasibilityRunnerResult,
)


_PUBLICATION_VERSION = 1

_CANONICAL_RELATIVE_PATH = Path(
    "strategy_research"
) / "generation_2c" / "portfolio_feasibility_result.json"


def _require_sha256(
    value: str,
    name: str,
) -> str:
    if not isinstance(value, str):
        raise TypeError(f"{name} must be str")

    if (
        not value.startswith("sha256:")
        or len(value) != 71
        or any(
            char not in "0123456789abcdef"
            for char in value[7:]
        )
    ):
        raise ValueError(
            f"{name} must be sha256 identity"
        )

    return value


@dataclass(frozen=True)
class Generation2CPortfolioFeasibilityPublicationResult:
    """Immutable result of Generation-2C filesystem publication."""

    output_path: Path
    semantic_result_identity: str
    artifact_identity: str
    published: bool

    def __post_init__(self) -> None:
        if not isinstance(self.output_path, Path):
            raise TypeError("output_path must be Path")

        _require_sha256(
            self.semantic_result_identity,
            "semantic_result_identity",
        )
        _require_sha256(
            self.artifact_identity,
            "artifact_identity",
        )

        if not isinstance(self.published, bool):
            raise TypeError("published must be bool")


def _verify_runner_result(
    runner_result: Generation2CPortfolioFeasibilityRunnerResult,
) -> Generation2CPortfolioFeasibilityResult:
    """
    Verify all semantic authority before any persistent filesystem mutation.
    """

    if not isinstance(
        runner_result,
        Generation2CPortfolioFeasibilityRunnerResult,
    ):
        raise TypeError(
            "runner_result must be "
            "Generation2CPortfolioFeasibilityRunnerResult"
        )

    canonical_result = runner_result.canonical_result

    if not isinstance(
        canonical_result,
        Generation2CPortfolioFeasibilityResult,
    ):
        raise TypeError(
            "canonical_result must be "
            "Generation2CPortfolioFeasibilityResult"
        )

    _require_sha256(
        runner_result.semantic_result_identity,
        "semantic_result_identity",
    )

    recomputed_identity = (
        compute_generation2c_portfolio_feasibility_result_identity(
            canonical_result
        )
    )

    if (
        runner_result.semantic_result_identity
        != recomputed_identity
    ):
        raise ValueError(
            "Generation-2C semantic result identity mismatch"
        )

    if (
        canonical_result.generation2b_semantic_identity
        != GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY
    ):
        raise ValueError(
            "Generation-2B semantic authority identity mismatch"
        )

    if (
        canonical_result.generation2b_artifact_identity
        != GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY
    ):
        raise ValueError(
            "Generation-2B artifact byte identity mismatch"
        )

    if (
        canonical_result.target_risk_fraction
        != GENERATION2C_TARGET_RISK_FRACTION
    ):
        raise ValueError(
            "target_risk_fraction must be 0.001"
        )

    if (
        canonical_result.strategy_hypothesis_ids
        != GENERATION2C_STRATEGY_IDS
    ):
        raise ValueError(
            "strategy_hypothesis_ids must match exact "
            "frozen Generation-2C family and order"
        )

    return canonical_result


def serialize_generation2c_portfolio_feasibility_publication(
    runner_result: Generation2CPortfolioFeasibilityRunnerResult,
) -> bytes:
    """
    Serialize the exact canonical Generation-2C publication document.

    This function is pure and performs no filesystem mutation.
    """

    canonical_result = _verify_runner_result(
        runner_result
    )

    document = {
        "publication_version": _PUBLICATION_VERSION,
        "semantic_result_identity": (
            runner_result.semantic_result_identity
        ),
        "result": _result_preimage(
            canonical_result
        ),
    }

    return (
        json.dumps(
            document,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
        ).encode("utf-8")
        + b"\n"
    )


def compute_generation2c_portfolio_feasibility_artifact_identity(
    serialized_bytes: bytes,
) -> str:
    """Hash the exact serialized publication bytes."""

    if not isinstance(serialized_bytes, bytes):
        raise TypeError(
            "serialized_bytes must be bytes"
        )

    return (
        "sha256:"
        + hashlib.sha256(
            serialized_bytes
        ).hexdigest()
    )


def _fsync_directory(path: Path) -> None:
    """
    Best-effort fsync of the destination directory.

    The publication artifact itself has already been fsynced before
    promotion. Directory fsync is performed where supported.
    """

    flags = os.O_RDONLY

    try:
        fd = os.open(path, flags)
    except OSError:
        return

    try:
        try:
            os.fsync(fd)
        except OSError:
            pass
    finally:
        os.close(fd)


def _existing_identical(
    destination: Path,
    serialized_bytes: bytes,
) -> bool:
    if not destination.exists():
        return False

    existing_bytes = destination.read_bytes()

    if existing_bytes == serialized_bytes:
        return True

    raise FileExistsError(
        "Generation-2C publication destination "
        "already contains different bytes"
    )


def publish_generation2c_portfolio_feasibility_result(
    runner_result: Generation2CPortfolioFeasibilityRunnerResult,
    *,
    results_root: Path = Path("results"),
) -> Generation2CPortfolioFeasibilityPublicationResult:
    """
    Atomically publish the frozen Generation-2C semantic result.

    All semantic and authority validation completes before the first
    persistent filesystem mutation.
    """

    if not isinstance(results_root, Path):
        raise TypeError("results_root must be Path")

    # Verify and serialize entirely in memory before filesystem mutation.
    serialized_bytes = (
        serialize_generation2c_portfolio_feasibility_publication(
            runner_result
        )
    )

    artifact_identity = (
        compute_generation2c_portfolio_feasibility_artifact_identity(
            serialized_bytes
        )
    )

    destination = (
        results_root
        / _CANONICAL_RELATIVE_PATH
    )

    # Existing identical publication is idempotent.
    if _existing_identical(
        destination,
        serialized_bytes,
    ):
        observed_identity = (
            compute_generation2c_portfolio_feasibility_artifact_identity(
                destination.read_bytes()
            )
        )

        if observed_identity != artifact_identity:
            raise ValueError(
                "Generation-2C destination artifact "
                "identity verification failed"
            )

        return Generation2CPortfolioFeasibilityPublicationResult(
            output_path=destination,
            semantic_result_identity=(
                runner_result.semantic_result_identity
            ),
            artifact_identity=artifact_identity,
            published=False,
        )

    destination.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    temporary_path: Path | None = None
    published = False

    try:
        fd, raw_temporary_path = tempfile.mkstemp(
            prefix=".portfolio_feasibility_result.",
            suffix=".tmp",
            dir=destination.parent,
        )
        temporary_path = Path(raw_temporary_path)

        try:
            with os.fdopen(fd, "wb") as handle:
                handle.write(serialized_bytes)
                handle.flush()
                os.fsync(handle.fileno())
        except BaseException:
            try:
                os.close(fd)
            except OSError:
                pass
            raise

        try:
            # Hard-link promotion provides atomic create-without-overwrite
            # semantics on the supported local filesystem boundary.
            os.link(
                temporary_path,
                destination,
            )
            published = True
        except FileExistsError:
            # A concurrent publisher may have won the race.
            if not _existing_identical(
                destination,
                serialized_bytes,
            ):
                raise

            published = False

        observed_bytes = destination.read_bytes()

        if observed_bytes != serialized_bytes:
            raise ValueError(
                "Generation-2C destination bytes "
                "do not match canonical serialization"
            )

        observed_identity = (
            compute_generation2c_portfolio_feasibility_artifact_identity(
                observed_bytes
            )
        )

        if observed_identity != artifact_identity:
            raise ValueError(
                "Generation-2C destination artifact "
                "identity verification failed"
            )

        _fsync_directory(
            destination.parent
        )

        return Generation2CPortfolioFeasibilityPublicationResult(
            output_path=destination,
            semantic_result_identity=(
                runner_result.semantic_result_identity
            ),
            artifact_identity=artifact_identity,
            published=published,
        )

    finally:
        if (
            temporary_path is not None
            and temporary_path.exists()
        ):
            try:
                temporary_path.unlink()
            except OSError:
                pass
