from __future__ import annotations

import hashlib
import json
from typing import Any


def compute_research_run_id(
    identity: dict[str, Any],
) -> str:
    """Compute an ID from a JSON-compatible identity dictionary.

    Dictionary keys must be strings. Mapping keys are sorted recursively, while
    list order remains significant. Values are serialized as represented; this
    function does not apply Unicode or semantic numeric normalization.
    """
    canonical = json.dumps(
        identity,
        allow_nan=False,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    )

    digest = hashlib.sha256(
        canonical.encode("utf-8")
    ).hexdigest()

    return f"sha256:{digest}"
