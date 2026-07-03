from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(slots=True)
class EffectSizeResult:
    cohen_d: float


class EffectSize:

    @staticmethod
    def cohen_d(
        sample_a,
        sample_b,
    ) -> EffectSizeResult:

        sample_a = np.asarray(sample_a)
        sample_b = np.asarray(sample_b)

        mean_diff = sample_a.mean() - sample_b.mean()

        n1 = len(sample_a)
        n2 = len(sample_b)

        var1 = sample_a.var(ddof=1)
        var2 = sample_b.var(ddof=1)

        pooled_std = np.sqrt(
            ((n1 - 1) * var1 + (n2 - 1) * var2)
            / (n1 + n2 - 2)
        )

        d = mean_diff / pooled_std

        return EffectSizeResult(
            cohen_d=float(d)
        )
