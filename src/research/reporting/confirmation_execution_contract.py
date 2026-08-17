from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re


__all__ = (
    "ConfirmationExecutionContract",
)


_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")


def _canonical_bytes(value: object) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _contract_identity(
    manifest_identity: str,
) -> str:
    payload = {
        "contract_version": 1,
        "manifest_identity": manifest_identity,
    }

    return (
        "sha256:"
        + hashlib.sha256(
            _canonical_bytes(payload)
        ).hexdigest()
    )


@dataclass(frozen=True)
class ConfirmationExecutionContract:

    manifest_identity: str
    contract_identity: str

    def __init__(
        self,
        *,
        manifest_identity: str,
    ) -> None:
        if (
            type(manifest_identity) is not str
            or _IDENTITY.fullmatch(manifest_identity) is None
        ):
            raise ValueError(
                "manifest_identity must be sha256:<64 lowercase hex>"
            )

        object.__setattr__(
            self,
            "manifest_identity",
            manifest_identity,
        )

        object.__setattr__(
            self,
            "contract_identity",
            _contract_identity(manifest_identity),
        )
