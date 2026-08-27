"""Generation-3 corrective V1 historical execution boundary.

This boundary preserves the original incomplete canonical result and writes
the corrected full-family evaluation to a separate exclusive-create path.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .generation3_historical_evaluation_result_materializer import (
    validate_generation3_historical_evaluation_result,
)
from .generation3_m150_production_loader_orchestration_integration import (
    build_generation3_m150_production_historical_result_payload,
)


GENERATION3_CORRECTIVE_V1_ORIGINAL_RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

GENERATION3_CORRECTIVE_V1_ORIGINAL_RESULT_SHA256 = (
    "d9724b6159fbf44870e944390f8e36644e46044bf02ef2037cb697a2c8068fc0"
)

GENERATION3_CORRECTIVE_V1_RESULT_DESTINATION = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result_corrective_v1.json"
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def execute_generation3_corrective_v1_historical_evaluation() -> None:
    """Build, validate, and exclusively publish corrected Generation-3 result."""
    original = GENERATION3_CORRECTIVE_V1_ORIGINAL_RESULT
    destination = GENERATION3_CORRECTIVE_V1_RESULT_DESTINATION

    if not original.is_file():
        raise RuntimeError(
            "Generation-3 original historical result is missing"
        )

    if _sha256(original) != GENERATION3_CORRECTIVE_V1_ORIGINAL_RESULT_SHA256:
        raise RuntimeError(
            "Generation-3 original historical result identity mismatch"
        )

    if destination.exists():
        raise RuntimeError(
            "Generation-3 corrective V1 result already exists; "
            "overwrite prohibited"
        )

    payload = build_generation3_m150_production_historical_result_payload()

    validate_generation3_historical_evaluation_result(payload)

    encoded = json.dumps(
        payload,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    )

    destination.parent.mkdir(parents=True, exist_ok=True)

    try:
        with destination.open("x", encoding="utf-8") as handle:
            handle.write(encoded)
            handle.write("\n")
            handle.flush()
    except FileExistsError as exc:
        raise RuntimeError(
            "Generation-3 corrective V1 result already exists; "
            "overwrite prohibited"
        ) from exc
