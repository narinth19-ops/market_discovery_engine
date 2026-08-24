"""Immutable result carrier for the frozen Phase-3 robustness evaluation."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json


def _identity(value: object) -> str:
    encoded = json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


@dataclass(frozen=True)
class Phase3RobustnessResult:
    contract_version: int
    robustness_classification: str
    result_identity: str

    def __init__(
        self,
        *,
        contract_version: int,
        robustness_classification: str,
    ) -> None:
        if not isinstance(contract_version, int):
            raise TypeError(
                "contract_version must be int"
            )

        if not isinstance(robustness_classification, str):
            raise TypeError(
                "robustness_classification must be str"
            )

        payload = {
            "contract_version": contract_version,
            "robustness_classification": robustness_classification,
        }

        object.__setattr__(
            self,
            "contract_version",
            contract_version,
        )
        object.__setattr__(
            self,
            "robustness_classification",
            robustness_classification,
        )
        object.__setattr__(
            self,
            "result_identity",
            _identity(payload),
        )
