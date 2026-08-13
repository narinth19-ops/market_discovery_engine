from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from src.research.temporal_stability.physical_schema_validation import (
    validate_physical_schema,
)
from src.research.temporal_stability.source_authority import (
    ValidatedAuthorityResult,
)
from src.research.temporal_stability.source_contract_registry import (
    get_contract_version,
    get_source_contract,
)


PHYSICAL_SCHEMA_SOURCE_IDS = (
    "S01",
    "S02",
    "S03",
    "S04",
    "S05",
    "S06",
    "S07",
    "S10",
    "S11",
    "S12",
    "S13",
    "S16",
    "S18",
)


def _authority(
    source_id: str,
    raw_bytes: bytes,
) -> ValidatedAuthorityResult:
    contract = get_source_contract(source_id)

    return ValidatedAuthorityResult(
        source_id=source_id,
        artifact_path=Path(
            f"/frozen/a1/{contract.canonical_name}"
        ),
        raw_bytes=raw_bytes,
        sha256=hashlib.sha256(raw_bytes).hexdigest(),
        byte_count=len(raw_bytes),
        authority_type=contract.authority.authority_type,
        contract_version=get_contract_version(),
    )


def test_physical_schema_inventory_is_closed() -> None:
    observed = tuple(
        source_id
        for source_id in PHYSICAL_SCHEMA_SOURCE_IDS
        if get_source_contract(source_id).physical_schema is not None
    )

    assert observed == PHYSICAL_SCHEMA_SOURCE_IDS


@pytest.mark.parametrize(
    "source_id",
    PHYSICAL_SCHEMA_SOURCE_IDS,
)
def test_every_physical_schema_has_minimal_valid_fixture(
    source_id: str,
) -> None:
    from tests.research.temporal_stability.physical_schema_fixture_factory import (
        build_minimal_valid_bytes,
    )

    raw_bytes = build_minimal_valid_bytes(source_id)

    result = validate_physical_schema(
        _authority(source_id, raw_bytes)
    )

    assert result.source_id == source_id
    assert result.source_schema_version == (
        get_source_contract(source_id)
        .authority
        .source_schema_version
    )
    assert result.raw_bytes == raw_bytes
