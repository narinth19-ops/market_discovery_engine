from __future__ import annotations

import csv
from pathlib import Path

from src.research.market_properties.models import (
    ValidatedMarketProperty,
)

from src.research.market_properties.registry import (
    MarketPropertyRegistry,
)


def load_market_property_registry(
    path: Path,
) -> MarketPropertyRegistry:

    if not path.exists():
        raise FileNotFoundError(
            path
        )

    properties: list[ValidatedMarketProperty] = []

    with path.open(
        newline="",
        encoding="utf-8",
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            properties.append(
                ValidatedMarketProperty(
                    property_id=row["property_id"],
                    property_name=row["property_name"],
                    market_state_definition=row[
                        "market_state_definition"
                    ],
                    representative_candidate=row[
                        "representative_candidate"
                    ],
                    evidence_level=row[
                        "evidence_level"
                    ],
                    confidence=row[
                        "confidence"
                    ],
                )
            )

    return MarketPropertyRegistry(
        properties
    )
