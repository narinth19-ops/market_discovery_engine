"""Deterministic Generation-3 Corrective V1 gross-property conclusion.

This boundary derives the statistical conclusion only from the exact frozen
corrective historical result.  It does not assess empirical transaction costs,
change scientific parameters, optimize hypotheses, publish an artifact, or
rerun historical evaluation.
"""

from __future__ import annotations

from collections import defaultdict
from functools import cache
import hashlib
import itertools
import json
from pathlib import Path
import random


GENERATION3_CORRECTIVE_V1_RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result_corrective_v1.json"
)

GENERATION3_CORRECTIVE_V1_RESULT_SHA256 = (
    "b31f3880db7b498215880c5bc47eb68424b574ad7b1c8adfe2e88b9713cf4591"
)

_GENERATION3_HYPOTHESIS_IDS = (
    "G3_DESIGN_02_V1",
    "G3_DESIGN_04_V1",
    "G3_DESIGN_07_V1",
    "G3_DESIGN_08_V1",
    "G3_DESIGN_10_V1",
)

_ALPHA = 0.05
_BOOTSTRAP_SEED = 20260828
_BOOTSTRAP_RESAMPLES = 100_000


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()

    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)

    return digest.hexdigest()


def _mean(values: list[float]) -> float:
    return sum(values) / len(values)


def _percentile(values: list[float], probability: float) -> float:
    position = (len(values) - 1) * probability
    lower = int(position)
    upper = min(lower + 1, len(values) - 1)
    weight = position - lower

    return (
        values[lower] * (1.0 - weight)
        + values[upper] * weight
    )


def _exact_one_sided_sign_flip_p(values: list[float]) -> float:
    observed = _mean(values)
    extreme = 0
    total = 0

    for signs in itertools.product((-1.0, 1.0), repeat=len(values)):
        permuted_mean = _mean([
            sign * value
            for sign, value in zip(signs, values)
        ])

        if permuted_mean >= observed - 1e-18:
            extreme += 1

        total += 1

    return extreme / total


def _bootstrap_interval(
    values: list[float],
    *,
    seed: int,
) -> tuple[float, float]:
    rng = random.Random(seed)
    n = len(values)
    samples: list[float] = []

    for _ in range(_BOOTSTRAP_RESAMPLES):
        samples.append(
            _mean([
                values[rng.randrange(n)]
                for _ in range(n)
            ])
        )

    samples.sort()

    return (
        _percentile(samples, 0.025),
        _percentile(samples, 0.975),
    )


@cache
def _derive_conclusion() -> dict[str, object]:
    path = GENERATION3_CORRECTIVE_V1_RESULT

    if not path.is_file():
        raise RuntimeError(
            "Generation-3 Corrective V1 result is missing"
        )

    if _sha256(path) != GENERATION3_CORRECTIVE_V1_RESULT_SHA256:
        raise RuntimeError(
            "Generation-3 Corrective V1 result SHA-256 mismatch"
        )

    with path.open("r", encoding="utf-8") as handle:
        document = json.load(handle)

    zero_cost_cells = {
        cell["strategy_hypothesis_id"]: cell
        for cell in document["hypothesis_results"]
        if cell["cost_scenario_id"] == "S00_EXPLICIT_ZERO"
    }

    if tuple(sorted(zero_cost_cells)) != tuple(
        sorted(_GENERATION3_HYPOTHESIS_IDS)
    ):
        raise RuntimeError(
            "Generation-3 Corrective V1 zero-cost family mismatch"
        )

    derived: list[dict[str, object]] = []

    for index, hypothesis_id in enumerate(_GENERATION3_HYPOTHESIS_IDS):
        cell = zero_cost_cells[hypothesis_id]
        yearly_trades: dict[int, list[float]] = defaultdict(list)

        for trade in cell["backtest_result"]["trades"]:
            year = int(trade["entry_timestamp"][:4])
            yearly_trades[year].append(
                float(trade["gross_price_return"])
            )

        annual_means = [
            _mean(yearly_trades[year])
            for year in sorted(yearly_trades)
        ]

        if len(annual_means) != 10:
            raise RuntimeError(
                "Generation-3 Corrective V1 annual block count mismatch"
            )

        raw_p = _exact_one_sided_sign_flip_p(annual_means)

        bootstrap_low, bootstrap_high = _bootstrap_interval(
            annual_means,
            seed=_BOOTSTRAP_SEED + index,
        )

        derived.append({
            "strategy_hypothesis_id": hypothesis_id,
            "annual_mean": _mean(annual_means),
            "annual_mean_bps": _mean(annual_means) * 10_000.0,
            "positive_years": sum(
                value > 0.0
                for value in annual_means
            ),
            "annual_year_count": len(annual_means),
            "exact_one_sided_sign_flip_p": raw_p,
            "bootstrap_95_low": bootstrap_low,
            "bootstrap_95_high": bootstrap_high,
            "bootstrap_95_lower_gt_zero": bootstrap_low > 0.0,
        })

    ordered = sorted(
        derived,
        key=lambda item: (
            item["exact_one_sided_sign_flip_p"],
            item["strategy_hypothesis_id"],
        ),
    )

    family_size = len(ordered)
    continue_rejecting = True
    running_adjusted = 0.0

    for rank, item in enumerate(ordered, start=1):
        denominator = family_size - rank + 1
        threshold = _ALPHA / denominator
        raw_p = float(item["exact_one_sided_sign_flip_p"])

        reject = continue_rejecting and raw_p <= threshold
        if not reject:
            continue_rejecting = False

        running_adjusted = max(
            running_adjusted,
            denominator * raw_p,
        )

        item["holm_threshold"] = threshold
        item["holm_adjusted_p"] = round(
            min(1.0, running_adjusted),
            6,
        )
        item["holm_reject"] = reject

    by_id = {
        item["strategy_hypothesis_id"]: item
        for item in ordered
    }

    conclusions: list[dict[str, object]] = []

    for hypothesis_id in _GENERATION3_HYPOTHESIS_IDS:
        item = dict(by_id[hypothesis_id])

        retained = (
            item["annual_mean"] > 0.0
            and item["bootstrap_95_lower_gt_zero"] is True
            and item["holm_reject"] is True
        )

        item["scientific_disposition"] = (
            "RETAINED_GROSS_PROPERTY"
            if retained
            else "NOT_RETAINED_GROSS_PROPERTY"
        )

        conclusions.append(item)

    rejections = sum(
        item["holm_reject"] is True
        for item in conclusions
    )

    return {
        "schema_version": 1,
        "source_corrective_result_sha256": (
            GENERATION3_CORRECTIVE_V1_RESULT_SHA256
        ),
        "claim_boundary": (
            "HISTORICAL_GROSS_MATHEMATICAL_PROPERTY_ONLY"
        ),
        "economic_feasibility_assessed": False,
        "empirical_transaction_costs_assessed": False,
        "optimization_performed": False,
        "bootstrap": {
            "unit": "calendar_year",
            "resamples": _BOOTSTRAP_RESAMPLES,
            "seed": _BOOTSTRAP_SEED,
            "interval": 0.95,
        },
        "multiplicity": {
            "method": "HOLM_FWER",
            "alpha": _ALPHA,
            "family_size": family_size,
            "rejections": rejections,
        },
        "hypothesis_conclusions": conclusions,
    }


def build_generation3_corrective_v1_gross_property_conclusion(
) -> dict[str, object]:
    """Return a fresh copy of the deterministic frozen-source conclusion."""
    return json.loads(
        json.dumps(
            _derive_conclusion(),
            ensure_ascii=False,
            allow_nan=False,
            sort_keys=True,
            separators=(",", ":"),
        )
    )


GENERATION3_CORRECTIVE_V1_GROSS_PROPERTY_CONCLUSION_DESTINATION = Path(
    "results/strategy_research/generation_3/"
    "gross_property_conclusion_corrective_v1.json"
)


def materialize_generation3_corrective_v1_gross_property_conclusion(
    *,
    destination: Path | None = None,
) -> None:
    """Exclusive-create the deterministic gross-property conclusion artifact."""
    target = (
        destination
        or GENERATION3_CORRECTIVE_V1_GROSS_PROPERTY_CONCLUSION_DESTINATION
    )

    if target.exists():
        raise RuntimeError(
            "Generation-3 gross-property conclusion already exists; "
            "overwrite prohibited"
        )

    document = (
        build_generation3_corrective_v1_gross_property_conclusion()
    )

    encoded = json.dumps(
        document,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    )

    target.parent.mkdir(parents=True, exist_ok=True)

    try:
        with target.open("x", encoding="utf-8") as handle:
            handle.write(encoded)
            handle.write("\n")
    except FileExistsError as exc:
        raise RuntimeError(
            "Generation-3 gross-property conclusion already exists; "
            "overwrite prohibited"
        ) from exc
