"""Generation-3 controlled empirical-spread retry authority V1.

This boundary authorizes retry of the exact mechanically selected
recoverable M152 acquisition cells.  It performs no network access and
does not authorize spread inference or economic evaluation.
"""

from __future__ import annotations

import hashlib
import json
from copy import deepcopy
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]

M151_PATH = ROOT / (
    "docs/strategy-research/generation-3/"
    "151-generation-3-multiperiod-empirical-spread-acquisition-authority-v1.json"
)

MANIFEST_PATH = ROOT / (
    "data/external/generation3/empirical_spread/"
    "multiperiod_v1/acquisition_manifest.jsonl"
)

M152_PATH = ROOT / (
    "results/strategy_research/generation_3/"
    "152-generation-3-multiperiod-empirical-spread-acquisition-execution-v1.json"
)

M153_PATH = ROOT / (
    "results/strategy_research/generation_3/"
    "153-generation-3-spread-acquisition-missingness-forensics-v1.json"
)

ORIGINAL_ACQUISITION_SCRIPT_PATH = ROOT / (
    "scripts/acquire_generation3_multiperiod_spread_v1.py"
)

M151_SHA256 = (
    "618b3bc2ee6e1c0c138ccc7c6a628cbf15b9921913aba8ca9778522cfa9716cb"
)

MANIFEST_SHA256 = (
    "5d6ff98492e69deed1e265331bf4c2b16501707ff85842c095e8133b0c975cc7"
)

M152_SHA256 = (
    "30cebb08992f2d9347647dfb76b35ea00c494177a58973a4dd9a043c89ff64c6"
)

M153_SHA256 = (
    "426f66c507362c1467be6dce9033b5740ce03081811d92c6efadfa7b33f5c767"
)

ORIGINAL_ACQUISITION_SCRIPT_SHA256 = (
    "4b3edecaa76f1bf8056b1d3105b8be6b3f22d6a54a6eda4fefa45d4b076ac3d2"
)

M151_AUTHORITY_IDENTITY = (
    "sha256:"
    "0ada10f38853f9cb7b3d2868d75eb93311f514f0255d9cc959b8e5a312887b46"
)

M153_FORENSICS_IDENTITY = (
    "sha256:"
    "e7a5c9432e31093ef3529438f66ee9cb6813151f570da952dbeda553a3e9becc"
)

RECOVERABLE_REASONS = (
    "TRANSPORT_ConnectTimeout",
    "TRANSPORT_ConnectionError",
    "TRANSPORT_HTTPError",
    "TRANSPORT_ReadTimeout",
)

_IDENTITY_FIELD = (
    "spread_acquisition_controlled_retry_authority_identity"
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_bytes(document: dict[str, Any]) -> bytes:
    return json.dumps(
        document,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


def _manifest_rows() -> list[dict[str, Any]]:
    return [
        json.loads(line)
        for line in MANIFEST_PATH.read_text(
            encoding="utf-8"
        ).splitlines()
        if line.strip()
    ]


def _retry_cell_ids() -> list[str]:
    return sorted(
        row["cell_id"]
        for row in _manifest_rows()
        if row["status"] == "REJECTED"
        and row["reason"] in RECOVERABLE_REASONS
    )


def compute_generation3_spread_acquisition_controlled_retry_authority_identity(
    document: dict[str, Any],
) -> str:
    payload = deepcopy(document)
    payload.pop(_IDENTITY_FIELD, None)

    return (
        "sha256:"
        + hashlib.sha256(
            _canonical_bytes(payload)
        ).hexdigest()
    )


def build_generation3_spread_acquisition_controlled_retry_authority(
) -> dict[str, Any]:
    rows = _manifest_rows()
    retry_ids = _retry_cell_ids()

    if len(rows) != 14400:
        raise ValueError("planned cell universe mismatch")

    if len(retry_ids) != 8907:
        raise ValueError("retry cell universe mismatch")

    if len(set(retry_ids)) != 8907:
        raise ValueError("retry cell identities are not unique")

    acquired = sum(
        row["status"] == "ACQUIRED"
        for row in rows
    )
    unavailable = sum(
        row["status"] == "UNAVAILABLE"
        for row in rows
    )

    if acquired != 5230:
        raise ValueError("acquired predecessor count mismatch")

    if unavailable != 263:
        raise ValueError(
            "structurally unavailable predecessor count mismatch"
        )

    document: dict[str, Any] = {
        "schema_version": 1,
        "feature": (
            "GENERATION3_SPREAD_ACQUISITION_"
            "CONTROLLED_RETRY_AUTHORITY_V1"
        ),
        "predecessor_evidence": {
            "m151_authority_identity": (
                M151_AUTHORITY_IDENTITY
            ),
            "m151_authority_sha256": M151_SHA256,
            "m152_execution_sha256": M152_SHA256,
            "m152_manifest_sha256": MANIFEST_SHA256,
            "m153_forensics_identity": (
                M153_FORENSICS_IDENTITY
            ),
            "m153_forensics_sha256": M153_SHA256,
            "original_acquisition_script_sha256": (
                ORIGINAL_ACQUISITION_SCRIPT_SHA256
            ),
        },
        "retry_universe": {
            "selection_basis": (
                "M152_MANIFEST_STATUS_REJECTED_AND_"
                "M153_RETRY_POTENTIALLY_RECOVERABLE_REASON"
            ),
            "retry_cell_count": 8907,
            "retry_cell_ids": retry_ids,
            "recoverable_reasons": list(
                RECOVERABLE_REASONS
            ),
        },
        "preservation": {
            "acquired_cell_count": 5230,
            "acquired_cells_may_be_retrieved_again": False,
            "acquired_raw_bytes_may_be_overwritten": False,
            "structurally_unavailable_cell_count": 263,
            "structurally_unavailable_cells_may_be_retried": False,
            "m152_manifest_may_be_overwritten": False,
            "m152_execution_result_may_be_overwritten": False,
            "m153_forensics_may_be_overwritten": False,
        },
        "authorization": {
            "network_retry_authorized": True,
            "authorized_cell_scope": (
                "EXACT_RETRY_UNIVERSE_ONLY"
            ),
            "retry_may_expand_cell_universe": False,
            "spread_values_may_influence_retry_selection": False,
            "profitability_may_influence_retry_selection": False,
            "representativeness_assessment_authorized": False,
            "spread_distribution_computation_authorized": False,
            "economic_evaluation_authorized": False,
        },
        "terminal_handling": {
            "http_404_or_empty_object": (
                "STRUCTURALLY_UNAVAILABLE"
            ),
            "successful_valid_payload": "ACQUIRED",
            "transport_or_5xx_after_fixed_retry_policy": (
                "UNRESOLVED"
            ),
            "invalid_payload": "INVALID",
            "silent_substitution_authorized": False,
        },
        "execution_status": "NOT_YET_RUN",
    }

    document[_IDENTITY_FIELD] = (
        compute_generation3_spread_acquisition_controlled_retry_authority_identity(
            document
        )
    )

    return document


def verify_generation3_spread_acquisition_controlled_retry_authority(
    document: dict[str, Any],
) -> None:
    if not isinstance(document, dict):
        raise TypeError("retry authority must be a dictionary")

    if _sha256(M151_PATH) != M151_SHA256:
        raise ValueError("M151 authority SHA-256 mismatch")

    if _sha256(MANIFEST_PATH) != MANIFEST_SHA256:
        raise ValueError("M152 manifest SHA-256 mismatch")

    if _sha256(M152_PATH) != M152_SHA256:
        raise ValueError("M152 execution SHA-256 mismatch")

    if _sha256(M153_PATH) != M153_SHA256:
        raise ValueError("M153 forensics SHA-256 mismatch")

    if (
        _sha256(ORIGINAL_ACQUISITION_SCRIPT_PATH)
        != ORIGINAL_ACQUISITION_SCRIPT_SHA256
    ):
        raise ValueError(
            "original acquisition script SHA-256 mismatch"
        )

    expected = (
        build_generation3_spread_acquisition_controlled_retry_authority()
    )

    if document != expected:
        raise ValueError(
            "controlled retry authority semantic mismatch"
        )

    observed_identity = document.get(
        _IDENTITY_FIELD
    )

    computed_identity = (
        compute_generation3_spread_acquisition_controlled_retry_authority_identity(
            document
        )
    )

    if observed_identity != computed_identity:
        raise ValueError(
            "controlled retry authority identity mismatch"
        )
