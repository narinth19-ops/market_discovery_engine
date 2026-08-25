from decimal import Decimal

import pytest

from src.research.strategy.generation2c_portfolio_feasibility_evaluator import (
    verify_generation2c_upstream_authority,
)


def test_generation2c_accepts_frozen_generation2b_authority():
    assert verify_generation2c_upstream_authority(
        semantic_identity=(
            "4afa59595084a5cf4065dcb38e4216fbd5916cb507a52ec3186bae403dad7393"
        ),
        artifact_identity=(
            "2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f"
        ),
        target_risk_fraction=Decimal("0.001"),
    ) is True


def test_generation2c_rejects_wrong_artifact_identity():
    with pytest.raises(ValueError):
        verify_generation2c_upstream_authority(
            semantic_identity=(
                "4afa59595084a5cf4065dcb38e4216fbd5916cb507a52ec3186bae403dad7393"
            ),
            artifact_identity="wrong",
            target_risk_fraction=Decimal("0.001"),
        )


def test_generation2c_rejects_wrong_target_risk():
    with pytest.raises(ValueError):
        verify_generation2c_upstream_authority(
            semantic_identity=(
                "4afa59595084a5cf4065dcb38e4216fbd5916cb507a52ec3186bae403dad7393"
            ),
            artifact_identity=(
                "2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f"
            ),
            target_risk_fraction=Decimal("0.002"),
        )
