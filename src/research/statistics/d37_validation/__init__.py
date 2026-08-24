"""Outcome-independent primitives for ADR-0005 D37 validation."""

from .primitives import (
    clopper_pearson_upper_bound,
    validation_rng,
)
from .mandatory_design_manifest import (
    MANDATORY_DESIGNS,
    SENTINEL_DESIGN_IDS,
    MandatoryDesign,
)

__all__ = (
    "clopper_pearson_upper_bound",
    "validation_rng",
    "MANDATORY_DESIGNS",
    "SENTINEL_DESIGN_IDS",
    "MandatoryDesign",
)
