from __future__ import annotations

from ast import literal_eval


def deserialize_expanded_filter(
    value: object,
) -> object:
    if not isinstance(value, str):
        return value

    parsed = literal_eval(value)

    if not isinstance(parsed, dict):
        raise ValueError(
            "expanded_filter must deserialize to a dict"
        )

    return parsed
