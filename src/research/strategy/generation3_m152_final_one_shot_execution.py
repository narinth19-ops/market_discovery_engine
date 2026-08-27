"""Final post-M145 Generation-3 one-shot historical execution boundary.

Calling the entrypoint performs the frozen production construction path,
validates the deterministic result payload, and publishes it exactly once.

Importing this module has no execution or publication side effects.
"""

from __future__ import annotations

import json
from pathlib import Path

from .generation3_historical_evaluation_authorized_launcher import (
    verify_generation3_authorized_launcher_authority,
)
from .generation3_historical_evaluation_result_materializer import (
    validate_generation3_historical_evaluation_result,
)
from .generation3_m150_production_loader_orchestration_integration import (
    build_generation3_m150_production_historical_result_payload,
)


GENERATION3_M152_RESULT_DESTINATION = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)


def execute_generation3_m152_final_one_shot_historical_evaluation() -> None:
    """Execute, validate, and exclusive-create the frozen historical result."""
    destination = GENERATION3_M152_RESULT_DESTINATION

    # Cheap fail-closed guard before any expensive production evaluation.
    if destination.exists():
        raise RuntimeError(
            "Generation-3 historical result already exists; overwrite prohibited"
        )

    verify_generation3_authorized_launcher_authority()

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
            "Generation-3 historical result already exists; overwrite prohibited"
        ) from exc
