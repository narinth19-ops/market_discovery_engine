from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re


__all__ = (
    "ValidatedEdgeRegistry",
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


def _registry_identity(
    edges: tuple[str, ...],
) -> str:
    payload = {
        "contract_version": 1,
        "edges": sorted(
            edges,
            key=lambda value: value.encode("utf-8"),
        ),
    }

    return (
        "sha256:"
        + hashlib.sha256(
            _canonical_bytes(payload)
        ).hexdigest()
    )


@dataclass(frozen=True)
class ValidatedEdgeRegistry:

    edges: tuple[str, ...]
    registry_identity: str

    def __init__(
        self,
        *,
        edges: tuple[str, ...],
    ) -> None:
        if type(edges) is not tuple:
            raise TypeError(
                "edges must be an exact tuple"
            )

        for edge in edges:
            if (
                type(edge) is not str
                or _IDENTITY.fullmatch(edge) is None
            ):
                raise ValueError(
                    "edge identity must be sha256:<64 lowercase hex>"
                )

        if len(set(edges)) != len(edges):
            raise ValueError(
                "duplicate edge identity"
            )

        object.__setattr__(
            self,
            "edges",
            edges,
        )
        object.__setattr__(
            self,
            "registry_identity",
            _registry_identity(edges),
        )

    @property
    def count(self) -> int:
        return len(self.edges)
