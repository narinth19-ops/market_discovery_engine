from __future__ import annotations


class FeatureDependencyError(Exception):
    """
    Raised when a feature requires input columns that are missing.
    """
