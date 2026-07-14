from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


class RobustnessValidatorProtocol:
    def validate(
        self,
        df: pd.DataFrame,
    ) -> pd.DataFrame:
        ...


@dataclass(frozen=True)
class RobustnessReport:
    validator: RobustnessValidatorProtocol

    def build(
        self,
        df: pd.DataFrame,
    ) -> pd.DataFrame:
        return self.validator.validate(
            df
        )
