from __future__ import annotations

import hashlib
import tempfile
from pathlib import Path

import pytest

from src.research.temporal_stability.artifact_attestation import (
    attest_source_artifact,
)

from src.research.temporal_stability.physical_schema_validation import (
    validate_physical_schema,
)
from src.research.temporal_stability.source_authority import (
    SourceAuthorityRequest,
    ValidatedAuthorityResult,
    validate_source_authority,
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


_TEST_ARTIFACT_ROOT = Path(
    tempfile.mkdtemp(prefix="physical-schema-inventory-")
)


def _authority(
    source_id: str,
    raw_bytes: bytes,
) -> ValidatedAuthorityResult:
    contract = get_source_contract(source_id)
    digest = hashlib.sha256(raw_bytes).hexdigest()

    artifact = (
        _TEST_ARTIFACT_ROOT
        / source_id
        / digest
    )
    artifact.parent.mkdir(parents=True, exist_ok=True)
    artifact.write_bytes(raw_bytes)

    return validate_source_authority(
        SourceAuthorityRequest(
            source_id=source_id,
            artifact_path=artifact,
            attestation=attest_source_artifact(
                source_id=source_id,
                artifact_identity="sha256:" + digest,
                expected_sha256=digest,
                authority_type=contract.authority.authority_type,
                contract_version=get_contract_version(),
                source_schema_version=(
                    contract.authority.source_schema_version
                ),
                issuer_identity="sha256:" + ("0" * 64),
            ),
        )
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
