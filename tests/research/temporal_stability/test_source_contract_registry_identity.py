from __future__ import annotations

import re

import pytest


_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")


def test_source_contract_registry_identity_boundary_exists() -> None:
    from src.research.temporal_stability.source_contract_registry_identity import (
        get_source_contract_registry_identity,
    )

    assert callable(get_source_contract_registry_identity)


def test_source_contract_registry_identity_is_canonical_sha256() -> None:
    from src.research.temporal_stability.source_contract_registry_identity import (
        get_source_contract_registry_identity,
    )

    identity = get_source_contract_registry_identity()

    assert _IDENTITY.fullmatch(identity) is not None


def test_source_contract_registry_identity_is_deterministic() -> None:
    from src.research.temporal_stability.source_contract_registry_identity import (
        get_source_contract_registry_identity,
    )

    assert (
        get_source_contract_registry_identity()
        == get_source_contract_registry_identity()
    )


def test_source_contract_registry_identity_serializes_enum_values_canonically() -> None:
    from src.research.temporal_stability.source_contract_registry_identity import (
        get_source_contract_registry_identity,
    )

    identity = get_source_contract_registry_identity()

    assert "SourceCategory." not in identity
