from __future__ import annotations


class CandidateParser:
    """
    Parse candidate names into filter mappings.

    Example:
        session=London__weekday=Wednesday

    becomes:
        {
            "session": "London",
            "weekday": "Wednesday",
        }
    """

    def parse(
        self,
        candidate: str,
    ) -> dict[str, str]:
        if not candidate:
            raise ValueError(
                "Candidate must not be empty"
            )

        components: dict[str, str] = {}

        for component in candidate.split("__"):
            if "=" not in component:
                raise ValueError(
                    "Invalid candidate component: "
                    f"{component!r}"
                )

            dimension, value = component.split(
                "=",
                maxsplit=1,
            )

            dimension = dimension.strip()
            value = value.strip()

            if not dimension or not value:
                raise ValueError(
                    "Invalid candidate component: "
                    f"{component!r}"
                )

            if dimension in components:
                raise ValueError(
                    "Duplicate candidate dimension: "
                    f"{dimension!r}"
                )

            components[dimension] = value

        return components
