from __future__ import annotations

import pandas as pd


SESSION_HOURS_UTC = {
    "asia": range(0, 8),
    "london": range(8, 13),
    "new_york": range(13, 22),
}


def assign_session(timestamp: pd.Timestamp) -> str:
    hour = timestamp.hour

    for session, hours in SESSION_HOURS_UTC.items():
        if hour in hours:
            return session

    return "other"


def add_session_column(
    observations: pd.DataFrame,
    timestamp_col: str = "entry_time",
) -> pd.DataFrame:
    result = observations.copy()

    if timestamp_col not in result.columns:
        raise ValueError(f"Missing timestamp column: {timestamp_col}")

    result["session"] = pd.to_datetime(result[timestamp_col]).apply(assign_session)

    return result


def summarize_by_session(
    observations: pd.DataFrame,
    r_col: str = "r",
    session_col: str = "session",
) -> pd.DataFrame:
    if r_col not in observations.columns:
        raise ValueError(f"Missing R column: {r_col}")

    if session_col not in observations.columns:
        raise ValueError(f"Missing session column: {session_col}")

    rows = []

    for session, group in observations.groupby(session_col):
        wins = group[group[r_col] > 0]
        losses = group[group[r_col] < 0]

        gross_profit = wins[r_col].sum()
        gross_loss = abs(losses[r_col].sum())

        profit_factor = (
            gross_profit / gross_loss
            if gross_loss > 0
            else float("inf")
        )

        rows.append(
            {
                "session": session,
                "count": len(group),
                "mean_r": group[r_col].mean(),
                "median_r": group[r_col].median(),
                "win_rate": (group[r_col] > 0).mean(),
                "gross_profit": gross_profit,
                "gross_loss": gross_loss,
                "profit_factor": profit_factor,
            }
        )

    return (
        pd.DataFrame(rows)
        .sort_values("profit_factor", ascending=False)
        .reset_index(drop=True)
    )
