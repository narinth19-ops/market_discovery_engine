from __future__ import annotations

import pandas as pd


class RefinementPropertyDominanceAudit:
    REQUIRED_COLUMNS = {
        "property",
        "property_value",
        "mean_family_score",
        "mean_yearly_r",
        "mean_positive_year_ratio",
        "mean_profit_factor",
        "worst_family_year_r",
    }

    OUTPUT_COLUMNS = [
        "property_a",
        "property_value_a",
        "property_b",
        "property_value_b",
        "score_gain",
        "return_gain",
        "stability_gain",
        "profit_factor_gain",
        "worst_year_gain",
        "classification",
    ]

    def build(
        self,
        source: pd.DataFrame,
    ) -> pd.DataFrame:
        self._validate_columns(
            source
        )

        records: list[dict[str, object]] = []

        rows = list(
            source.iterrows()
        )

        for _, left in rows:
            for _, right in rows:
                if (
                    left["property"],
                    left["property_value"],
                ) == (
                    right["property"],
                    right["property_value"],
                ):
                    continue

                left_dominates = (
                    left["mean_family_score"]
                    >= right["mean_family_score"]
                    and left["mean_yearly_r"]
                    >= right["mean_yearly_r"]
                    and left["mean_positive_year_ratio"]
                    >= right["mean_positive_year_ratio"]
                    and left["mean_profit_factor"]
                    >= right["mean_profit_factor"]
                    and left["worst_family_year_r"]
                    >= right["worst_family_year_r"]
                    and (
                        left["mean_family_score"]
                        > right["mean_family_score"]
                        or left["mean_yearly_r"]
                        > right["mean_yearly_r"]
                        or left["mean_positive_year_ratio"]
                        > right["mean_positive_year_ratio"]
                        or left["mean_profit_factor"]
                        > right["mean_profit_factor"]
                        or left["worst_family_year_r"]
                        > right["worst_family_year_r"]
                    )
                )

                right_dominates = (
                    right["mean_family_score"]
                    >= left["mean_family_score"]
                    and right["mean_yearly_r"]
                    >= left["mean_yearly_r"]
                    and right["mean_positive_year_ratio"]
                    >= left["mean_positive_year_ratio"]
                    and right["mean_profit_factor"]
                    >= left["mean_profit_factor"]
                    and right["worst_family_year_r"]
                    >= left["worst_family_year_r"]
                    and (
                        right["mean_family_score"]
                        > left["mean_family_score"]
                        or right["mean_yearly_r"]
                        > left["mean_yearly_r"]
                        or right["mean_positive_year_ratio"]
                        > left["mean_positive_year_ratio"]
                        or right["mean_profit_factor"]
                        > left["mean_profit_factor"]
                        or right["worst_family_year_r"]
                        > left["worst_family_year_r"]
                    )
                )

                if not left_dominates:
                    continue

                records.append(
                    {
                        "property_a": left["property"],
                        "property_value_a": left["property_value"],
                        "property_b": right["property"],
                        "property_value_b": right["property_value"],
                        "score_gain": (
                            left["mean_family_score"]
                            - right["mean_family_score"]
                        ),
                        "return_gain": (
                            left["mean_yearly_r"]
                            - right["mean_yearly_r"]
                        ),
                        "stability_gain": (
                            left["mean_positive_year_ratio"]
                            - right["mean_positive_year_ratio"]
                        ),
                        "profit_factor_gain": (
                            left["mean_profit_factor"]
                            - right["mean_profit_factor"]
                        ),
                        "worst_year_gain": (
                            left["worst_family_year_r"]
                            - right["worst_family_year_r"]
                        ),
                        "classification": "dominates",
                    }
                )

        if not records:
            return pd.DataFrame(
                columns=self.OUTPUT_COLUMNS
            )

        return pd.DataFrame.from_records(
            records
        )[self.OUTPUT_COLUMNS]

    @staticmethod
    def _validate_columns(
        source: pd.DataFrame,
    ) -> None:
        missing = (
            RefinementPropertyDominanceAudit.REQUIRED_COLUMNS
            - set(source.columns)
        )

        if missing:
            raise ValueError(
                "missing required columns: "
                f"{sorted(missing)}"
            )
