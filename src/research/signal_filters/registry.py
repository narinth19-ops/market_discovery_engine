from __future__ import annotations

from src.research.signal_filters.base import SignalFilter


class SignalFilterRegistry:
    def __init__(self) -> None:
        self._filters: dict[
            str,
            type[SignalFilter],
        ] = {}

    def register(
        self,
        name: str,
        filter_type: type[SignalFilter],
    ) -> None:
        if name in self._filters:
            raise ValueError(
                f"Signal filter already registered: {name}"
            )

        if not isinstance(filter_type, type) or not issubclass(
            filter_type,
            SignalFilter,
        ):
            raise TypeError(
                "filter_type must be a SignalFilter subclass"
            )

        self._filters[name] = filter_type

    def resolve(
        self,
        name: str,
    ) -> type[SignalFilter]:
        try:
            return self._filters[name]
        except KeyError as error:
            raise KeyError(
                f"Unknown signal filter: {name}"
            ) from error
