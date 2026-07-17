from pathlib import Path

from scripts.run_candidate_discovery import load_year_csv


def test_load_year_csv_contains_range_compression_ratio():
    path = Path(
        "data/unzipped/xauusd_2015/"
        "DAT_ASCII_XAUUSD_M1_2015.csv"
    )

    result = load_year_csv(path)

    assert (
        "range_compression_ratio_20"
        in result.columns
    )
