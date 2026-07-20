from __future__ import annotations

from typing import Any, Mapping


def canonical_candidate_name(
    filters: Mapping[str, Any],
    fallback_name: str | None = None,
) -> str:

    if not filters:
        if fallback_name is not None:
            return fallback_name

        return ""

    return "__".join(
        f"{key}={value}"
        for key, value in sorted(
            filters.items()
        )
    )
