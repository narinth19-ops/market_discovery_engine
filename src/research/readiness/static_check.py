from __future__ import annotations


class StaticReadinessCheck:
    def __init__(
        self,
        result,
    ) -> None:
        self._result = result

    def run(self):
        return self._result
