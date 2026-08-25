from __future__ import annotations

from decimal import Decimal

import pytest


SCALE = Decimal("0.001")


def _module():
    from src.research.strategy import (
        generation2b_risk_normalized_reconciliation,
    )

    return generation2b_risk_normalized_reconciliation


def _g2a():
    module = _module()

    return module.Generation2AReconciliationReference(
        strategy_hypothesis_id="STRAT_G1_0001_V1",
        classification="N1",
        normalized_cumulative=Decimal("100"),
        normalized_mean=Decimal("2"),
        early=Decimal("20"),
        middle=Decimal("30"),
        late=Decimal("50"),
        second_half=Decimal("60"),
        positive_year_count=8,
        negative_year_count=3,
        active_year_count=11,
        nonpositive_rolling_window_count=1,
        rolling_window_count=9,
        top_one_percent_count=10,
        top_one_percent_contribution=Decimal("0.02"),
        cumulative_excluding_top_one_percent=Decimal("40"),
    )


def _g2b():
    module = _module()

    return module.Generation2BReconciliationSubject(
        strategy_hypothesis_id="STRAT_G1_0001_V1",
        classification="N1",
        gross_sized_cumulative=Decimal("0.100"),
        gross_sized_mean=Decimal("0.002"),
        early=Decimal("0.020"),
        middle=Decimal("0.030"),
        late=Decimal("0.050"),
        second_half=Decimal("0.060"),
        positive_year_count=8,
        negative_year_count=3,
        active_year_count=11,
        nonpositive_rolling_window_count=1,
        rolling_window_count=9,
        top_one_percent_count=10,
        top_one_percent_contribution=Decimal("0.02"),
        cumulative_excluding_top_one_percent=Decimal("0.040"),
    )


def test_reconciliation_surface_exists() -> None:
    module = _module()

    assert hasattr(
        module,
        "Generation2AReconciliationReference",
    )
    assert hasattr(
        module,
        "Generation2BReconciliationSubject",
    )
    assert hasattr(
        module,
        "Generation2BReconciliationResult",
    )
    assert hasattr(
        module,
        "verify_generation2b_reconciliation",
    )


def test_reconciliation_uses_frozen_positive_scale() -> None:
    module = _module()

    assert module.TARGET_RISK_FRACTION == SCALE


def test_matching_scalar_transform_passes() -> None:
    module = _module()

    result = module.verify_generation2b_reconciliation(
        _g2a(),
        _g2b(),
    )

    assert result.reconciled is True


def test_cumulative_must_be_exact_scaled_value() -> None:
    module = _module()
    subject = _g2b()

    bad = module.Generation2BReconciliationSubject(
        **{
            **subject.__dict__,
            "gross_sized_cumulative": Decimal("0.101"),
        }
    )

    with pytest.raises(ValueError):
        module.verify_generation2b_reconciliation(
            _g2a(),
            bad,
        )


def test_mean_must_be_exact_scaled_value() -> None:
    module = _module()
    subject = _g2b()

    bad = module.Generation2BReconciliationSubject(
        **{
            **subject.__dict__,
            "gross_sized_mean": Decimal("0.0021"),
        }
    )

    with pytest.raises(ValueError):
        module.verify_generation2b_reconciliation(
            _g2a(),
            bad,
        )


@pytest.mark.parametrize(
    "field",
    [
        "early",
        "middle",
        "late",
        "second_half",
        "cumulative_excluding_top_one_percent",
    ],
)
def test_scaled_temporal_and_concentration_values_are_exact(
    field: str,
) -> None:
    module = _module()
    subject = _g2b()

    values = dict(subject.__dict__)
    values[field] = values[field] + Decimal("0.001")

    bad = module.Generation2BReconciliationSubject(
        **values
    )

    with pytest.raises(ValueError):
        module.verify_generation2b_reconciliation(
            _g2a(),
            bad,
        )


def test_classification_must_be_preserved() -> None:
    module = _module()
    subject = _g2b()

    bad = module.Generation2BReconciliationSubject(
        **{
            **subject.__dict__,
            "classification": "N3",
        }
    )

    with pytest.raises(ValueError):
        module.verify_generation2b_reconciliation(
            _g2a(),
            bad,
        )


@pytest.mark.parametrize(
    "field",
    [
        "positive_year_count",
        "negative_year_count",
        "active_year_count",
        "nonpositive_rolling_window_count",
        "rolling_window_count",
        "top_one_percent_count",
    ],
)
def test_discrete_structure_must_be_preserved(
    field: str,
) -> None:
    module = _module()
    subject = _g2b()

    values = dict(subject.__dict__)

    if field in {
        "positive_year_count",
        "negative_year_count",
    }:
        values[field] -= 1
    else:
        values[field] += 1

    bad = module.Generation2BReconciliationSubject(
        **values
    )

    with pytest.raises(ValueError):
        module.verify_generation2b_reconciliation(
            _g2a(),
            bad,
        )


def test_top_one_percent_positive_contribution_is_scale_invariant() -> None:
    module = _module()
    subject = _g2b()

    bad = module.Generation2BReconciliationSubject(
        **{
            **subject.__dict__,
            "top_one_percent_contribution": Decimal("0.021"),
        }
    )

    with pytest.raises(ValueError):
        module.verify_generation2b_reconciliation(
            _g2a(),
            bad,
        )


def test_strategy_identity_must_match() -> None:
    module = _module()
    subject = _g2b()

    bad = module.Generation2BReconciliationSubject(
        **{
            **subject.__dict__,
            "strategy_hypothesis_id":
                "STRAT_G1_0002_V1",
        }
    )

    with pytest.raises(ValueError):
        module.verify_generation2b_reconciliation(
            _g2a(),
            bad,
        )


def test_reconciliation_result_is_immutable() -> None:
    module = _module()

    result = module.verify_generation2b_reconciliation(
        _g2a(),
        _g2b(),
    )

    with pytest.raises(Exception):
        result.reconciled = False
