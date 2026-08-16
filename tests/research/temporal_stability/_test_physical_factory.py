from __future__ import annotations

import hashlib

from src.research.temporal_stability.physical_schema_validation import (
    ValidatedPhysicalDataset,
    validate_physical_schema,
)
from src.research.temporal_stability.source_authority import (
    ValidatedAuthorityResult,
)


def make_validated_physical_dataset(
    **kwargs: object,
) -> ValidatedPhysicalDataset:
    raw_bytes = kwargs["raw_bytes"]
    assert isinstance(raw_bytes, bytes)

    authority = ValidatedAuthorityResult(
        source_id=kwargs["source_id"],
        raw_bytes=raw_bytes,
        sha256=hashlib.sha256(raw_bytes).hexdigest(),
        byte_count=len(raw_bytes),
        authority_type=kwargs["authority_type"],
        contract_version=kwargs["contract_version"],
        validation_state="VALIDATED",
    )

    return validate_physical_schema(authority)
