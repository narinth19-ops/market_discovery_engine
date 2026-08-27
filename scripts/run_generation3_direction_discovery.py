from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

from src.research.strategy.generation3_direction_discovery_execution import (
    OBSERVATION_COLUMNS,
    DirectionDiscoveryExecution,
    load_raw_prices,
    materialize_one_shot,
    verify_result,
)


def _sha256(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("authorization", type=Path)
    args = parser.parse_args()
    authority = json.loads(args.authorization.read_text())
    if authority.get("runtime_invocation_authorized") is not True:
        raise RuntimeError("production runtime invocation is not authorized")
    for binding in authority["production_input_bindings"]:
        path = Path(binding["path"])
        if _sha256(path) != binding["sha256"]:
            raise RuntimeError(f"input identity mismatch: {path}")
    observations = {
        year: pd.read_parquet(
            f"data/cache/observations/observations_{year}.parquet",
            columns=OBSERVATION_COLUMNS,
        )
        for year in range(2015, 2026)
    }
    registry = json.loads(
        Path("docs/strategy-research/generation-3/04-generation-3-hypothesis-registry.json").read_text()
    )["records"]
    raw_paths = [Path(f"data/unzipped/xauusd_{year}/DAT_ASCII_XAUUSD_M1_{year}.csv") for year in range(2016, 2027)]
    result = DirectionDiscoveryExecution().execute(
        observations_by_year=observations,
        raw_prices=load_raw_prices(raw_paths),
        registry_records=registry,
        protocol_identities=authority["protocol_identities"],
        raw_input_identities=authority["production_input_bindings"],
        runtime_implementation_identities=authority["runtime_implementation_identities"],
    )
    verify_result(result)
    materialize_one_shot(result, Path(authority["canonical_result_destination"]))
    print(result["direction_discovery_result_identity"])


if __name__ == "__main__":
    main()
