from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ValidatedMarketProperty:
    property_id: str
    property_name: str
    market_state_definition: str
    representative_candidate: str
    evidence_level: str
    confidence: str
