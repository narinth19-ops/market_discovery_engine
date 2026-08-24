from __future__ import annotations

import hashlib
import json
import math

import numpy as np
from scipy.special import betaincinv

_VALIDATION_NAMESPACE = "ADR0005_D37_NULL_CALIBRATION_V1"


def validation_rng(
    *,
    protocol_version: str,
    design_identity: str,
    shard_identity: str,
) -> np.random.Generator:
    """Return the deterministic validation-only stream for one shard."""

    components = (
        protocol_version,
        design_identity,
        shard_identity,
    )
    if any(
        not isinstance(component, str)
        or not component.strip()
        for component in components
    ):
        raise ValueError(
            "identity components must be non-empty strings"
        )

    payload = json.dumps(
        {
            "namespace": _VALIDATION_NAMESPACE,
            "protocol_version": protocol_version,
            "design_identity": design_identity,
            "shard_identity": shard_identity,
        },
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    digest = hashlib.sha256(payload).digest()
    seed = int.from_bytes(
        digest[:16],
        byteorder="big",
        signed=False,
    )
    return np.random.Generator(
        np.random.PCG64(seed)
    )


def clopper_pearson_upper_bound(
    *,
    rejection_count: int,
    replication_count: int,
    mandatory_cell_count: int,
) -> float:
    """Exact simultaneous one-sided binomial upper confidence bound."""

    for name, value in (
        ("rejection_count", rejection_count),
        ("replication_count", replication_count),
        ("mandatory_cell_count", mandatory_cell_count),
    ):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(
                f"{name} must be an integer"
            )

    if replication_count <= 0:
        raise ValueError(
            "replication_count must be positive"
        )
    if mandatory_cell_count <= 0:
        raise ValueError(
            "mandatory_cell_count must be positive"
        )
    if not 0 <= rejection_count <= replication_count:
        raise ValueError(
            "rejection_count must be between zero and replication_count"
        )

    if rejection_count == replication_count:
        return 1.0

    family_alpha = 0.01 / mandatory_cell_count
    if rejection_count == 0:
        return -math.expm1(
            math.log(family_alpha)
            / replication_count
        )

    confidence_level = 1.0 - family_alpha
    upper = float(
        betaincinv(
            rejection_count + 1,
            replication_count - rejection_count,
            confidence_level,
        )
    )
    if not math.isfinite(upper):
        raise ArithmeticError(
            "exact binomial upper bound is not finite"
        )
    return upper
