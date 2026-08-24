from __future__ import annotations

import math

import numpy as np
import pytest

from src.research.statistics.d37_validation.primitives import (
    clopper_pearson_upper_bound,
    validation_rng,
)


def test_validation_rng_replays_identical_shard() -> None:
    first = validation_rng(
        protocol_version="D37_V1",
        design_identity="design-n1-s1-n36",
        shard_identity="shard-0001",
    ).standard_normal(16)
    repeated = validation_rng(
        protocol_version="D37_V1",
        design_identity="design-n1-s1-n36",
        shard_identity="shard-0001",
    ).standard_normal(16)

    np.testing.assert_array_equal(first, repeated)


def test_validation_rng_separates_design_and_shard_streams() -> None:
    base = validation_rng(
        protocol_version="D37_V1",
        design_identity="design-a",
        shard_identity="shard-a",
    ).integers(0, 2**63, size=16)
    other_design = validation_rng(
        protocol_version="D37_V1",
        design_identity="design-b",
        shard_identity="shard-a",
    ).integers(0, 2**63, size=16)
    other_shard = validation_rng(
        protocol_version="D37_V1",
        design_identity="design-a",
        shard_identity="shard-b",
    ).integers(0, 2**63, size=16)

    assert not np.array_equal(base, other_design)
    assert not np.array_equal(base, other_shard)


def test_validation_rng_is_independent_of_shard_execution_order() -> None:
    def draw(shard_identity: str) -> np.ndarray:
        return validation_rng(
            protocol_version="D37_V1",
            design_identity="design-a",
            shard_identity=shard_identity,
        ).random(8)

    forward = {
        shard: draw(shard)
        for shard in ("shard-1", "shard-2")
    }
    reverse = {
        shard: draw(shard)
        for shard in ("shard-2", "shard-1")
    }

    np.testing.assert_array_equal(
        forward["shard-1"],
        reverse["shard-1"],
    )
    np.testing.assert_array_equal(
        forward["shard-2"],
        reverse["shard-2"],
    )


def test_clopper_pearson_zero_rejections_matches_exact_formula() -> None:
    result = clopper_pearson_upper_bound(
        rejection_count=0,
        replication_count=100,
        mandatory_cell_count=1,
    )

    assert result == pytest.approx(
        1.0 - math.pow(0.01, 1.0 / 100.0)
    )


def test_clopper_pearson_matches_beta_quantile_reference() -> None:
    assert clopper_pearson_upper_bound(
        rejection_count=1,
        replication_count=100,
        mandatory_cell_count=1,
    ) == pytest.approx(
        0.06454273204858163,
        abs=1e-15,
    )


def test_clopper_pearson_uses_family_adjusted_confidence() -> None:
    adjusted = clopper_pearson_upper_bound(
        rejection_count=10,
        replication_count=1000,
        mandatory_cell_count=374,
    )
    unadjusted = clopper_pearson_upper_bound(
        rejection_count=10,
        replication_count=1000,
        mandatory_cell_count=1,
    )

    assert adjusted == pytest.approx(
        0.029444083935854588,
        abs=1e-15,
    )
    assert adjusted > unadjusted


def test_clopper_pearson_all_rejections_has_unit_upper_bound() -> None:
    assert clopper_pearson_upper_bound(
        rejection_count=25,
        replication_count=25,
        mandatory_cell_count=10,
    ) == 1.0


@pytest.mark.parametrize(
    ("rejection_count", "replication_count", "mandatory_cell_count"),
    [
        (-1, 10, 1),
        (11, 10, 1),
        (0, 0, 1),
        (0, 10, 0),
    ],
)
def test_clopper_pearson_rejects_invalid_counts(
    rejection_count: int,
    replication_count: int,
    mandatory_cell_count: int,
) -> None:
    with pytest.raises(ValueError):
        clopper_pearson_upper_bound(
            rejection_count=rejection_count,
            replication_count=replication_count,
            mandatory_cell_count=mandatory_cell_count,
        )


@pytest.mark.parametrize(
    "empty_value",
    ["", "   "],
)
def test_validation_rng_rejects_empty_identity_component(
    empty_value: str,
) -> None:
    with pytest.raises(
        ValueError,
        match="identity components must be non-empty strings",
    ):
        validation_rng(
            protocol_version="D37_V1",
            design_identity=empty_value,
            shard_identity="shard-a",
        )
