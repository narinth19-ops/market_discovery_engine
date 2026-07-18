from __future__ import annotations

import pytest


def test_statistical_validation_readiness_requires_implementation():
    from src.research.readiness.statistical_validation_check import (
        StatisticalValidationReadinessCheck,
    )

    assert StatisticalValidationReadinessCheck is not None


def test_statistical_validation_readiness_passes_when_dependencies_exist():
    from src.research.readiness.statistical_validation_check import (
        StatisticalValidationReadinessCheck,
    )

    result = StatisticalValidationReadinessCheck().validate(
        available_columns={
            "candidate",
            "mean_r",
            "p_value",
        },
        edge_test_class=object,
        effect_size_class=object,
        statistical_power_class=object,
        fdr_class=object,
    )

    assert result.passed is True


def test_statistical_validation_readiness_detects_missing_columns():
    from src.research.readiness.statistical_validation_check import (
        StatisticalValidationReadinessCheck,
    )

    result = StatisticalValidationReadinessCheck().validate(
        available_columns={
            "candidate",
        },
        edge_test_class=object,
        effect_size_class=object,
        statistical_power_class=object,
        fdr_class=object,
    )

    assert result.passed is False
    assert "mean_r" in result.missing_columns
    assert "p_value" in result.missing_columns


def test_statistical_validation_readiness_requires_fdr():
    from src.research.readiness.statistical_validation_check import (
        StatisticalValidationReadinessCheck,
    )

    result = StatisticalValidationReadinessCheck().validate(
        available_columns={
            "candidate",
            "mean_r",
            "p_value",
        },
        edge_test_class=object,
        effect_size_class=object,
        statistical_power_class=object,
        fdr_class=None,
    )

    assert result.passed is False
