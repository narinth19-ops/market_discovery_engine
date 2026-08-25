"""Generation-2B corrected execution launcher authority boundary."""

from __future__ import annotations

from dataclasses import dataclass, fields
import os
from pathlib import Path

from .generation2a_normalized_ledger_ingress import (
    GENERATION2A_STRATEGY_IDS,
)


CORRECTED_EXECUTION_MANIFEST_IDENTITY = (
    "sha256:"
    "d9b48ce549102049cace185852ae1a926c0eb604b92d40854bdb76c9888a3cfc"
)

GENERATION2A_NORMALIZED_RESULT_IDENTITY = (
    "sha256:"
    "6f3fe56780e5b203bf7bc7034561859d961bede85a342ce871b38a6cbf4517e9"
)

CORRECTED_PHASE2B_BATCH_RESULT_IDENTITY = (
    "sha256:"
    "c4f72c963e320bc6a5e4c0c910519d53af61667a315705fe19019ed700fb8ed0"
)

GENERATION2B_STRATEGY_IDS = GENERATION2A_STRATEGY_IDS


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
class Generation2BExecutionLaunchAuthority:
    execution_manifest_identity: str
    generation2a_normalized_result_identity: str
    phase2b_batch_result_identity: str
    ledger_identities: tuple[
        tuple[str, str],
        ...,
    ]

    def __post_init__(self) -> None:
        _require_sha256(
            self.execution_manifest_identity,
            "execution_manifest_identity",
        )
        _require_sha256(
            self.generation2a_normalized_result_identity,
            "generation2a_normalized_result_identity",
        )
        _require_sha256(
            self.phase2b_batch_result_identity,
            "phase2b_batch_result_identity",
        )

        if (
            self.execution_manifest_identity
            != CORRECTED_EXECUTION_MANIFEST_IDENTITY
        ):
            raise ValueError(
                "corrected Generation-2B execution manifest "
                "identity mismatch"
            )

        if (
            self.generation2a_normalized_result_identity
            != GENERATION2A_NORMALIZED_RESULT_IDENTITY
        ):
            raise ValueError(
                "Generation-2A normalized result identity mismatch"
            )

        if (
            self.phase2b_batch_result_identity
            != CORRECTED_PHASE2B_BATCH_RESULT_IDENTITY
        ):
            raise ValueError(
                "corrected Phase-2B batch result identity mismatch"
            )

        if not isinstance(self.ledger_identities, tuple):
            raise TypeError(
                "ledger_identities must be tuple"
            )

        observed = tuple(
            item[0]
            for item in self.ledger_identities
        )

        if observed != GENERATION2B_STRATEGY_IDS:
            raise ValueError(
                "ledger identities must match exact "
                "Generation-2B family and order"
            )

        for item in self.ledger_identities:
            if (
                not isinstance(item, tuple)
                or len(item) != 2
            ):
                raise ValueError(
                    "ledger identity entry must be "
                    "(strategy_id, sha256)"
                )

            strategy_id, identity = item

            if strategy_id not in GENERATION2B_STRATEGY_IDS:
                raise ValueError(
                    "unknown Generation-2B strategy id"
                )

            _require_sha256(
                identity,
                f"{strategy_id} ledger identity",
            )


@dataclass(frozen=True)
class Generation2BExecutionLaunchResult:
    execution_result_identity: str
    result_path: Path

    def __post_init__(self) -> None:
        _require_sha256(
            self.execution_result_identity,
            "execution_result_identity",
        )

        if not isinstance(self.result_path, Path):
            raise TypeError(
                "result_path must be Path"
            )


def _write_new_result_artifact(
    target: Path,
    payload: bytes,
) -> None:
    """Write a new result artifact without overwriting existing authority."""

    if not isinstance(target, Path):
        raise TypeError("target must be Path")

    if not isinstance(payload, bytes):
        raise TypeError("payload must be bytes")

    target.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    flags = (
        os.O_WRONLY
        | os.O_CREAT
        | os.O_EXCL
    )

    fd = os.open(
        target,
        flags,
        0o644,
    )

    try:
        with os.fdopen(fd, "wb") as f:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
    except Exception:
        try:
            target.unlink()
        except FileNotFoundError:
            pass
        raise


def launch_generation2b_corrected_execution(
    *,
    authority: Generation2BExecutionLaunchAuthority,
    result_path: Path,
) -> Generation2BExecutionLaunchResult:
    """
    Reserved orchestration boundary.

    Full artifact verification, ledger loading, G2A-reference reconstruction,
    runner execution, materialization, identity computation, and publication
    are intentionally not wired until their integration contract is frozen.
    """

    if not isinstance(
        authority,
        Generation2BExecutionLaunchAuthority,
    ):
        raise TypeError(
            "authority must be "
            "Generation2BExecutionLaunchAuthority"
        )

    if not isinstance(result_path, Path):
        raise TypeError(
            "result_path must be Path"
        )

    raise NotImplementedError(
        "Generation-2B corrected execution integration "
        "is not yet frozen"
    )
