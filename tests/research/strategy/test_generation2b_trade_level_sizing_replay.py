from __future__ import annotations

from dataclasses import FrozenInstanceError, replace
from decimal import (
    Clamped,
    Context,
    Decimal,
    DivisionByZero,
    FloatOperation,
    Inexact,
    InvalidOperation,
    Overflow,
    ROUND_DOWN,
    ROUND_HALF_EVEN,
    Rounded,
    Subnormal,
    Underflow,
    getcontext,
    localcontext,
)
import hashlib
import json
from pathlib import Path

import pytest


REPLAY_AUTHORITY_IDENTITY = (
    "sha256:"
    "0da17b25695ea103e578d2678762297d"
    "f9bc34a4c082ad7155490008da61ac6f"
)

G2B_EXECUTION_MANIFEST_IDENTITY = (
    "sha256:"
    "d9b48ce549102049cace185852ae1a926"
    "c0eb604b92d40854bdb76c9888a3cfc"
)

G2A_NORMALIZED_RESULT_IDENTITY = (
    "sha256:"
    "6f3fe56780e5b203bf7bc7034561859d"
    "961bede85a342ce871b38a6cbf4517e9"
)

PHASE2B_BATCH_RESULT_IDENTITY = (
    "sha256:"
    "c4f72c963e320bc6a5e4c0c910519d5"
    "3af61667a315705fe19019ed700fb8ed0"
)

G2B_SIZING_EVALUATOR_CODE_IDENTITY = (
    "sha256:"
    "a6fd8d72e6a286064349ada84fee0fe5"
    "71cd5e60dfe149f35caa3511eef33a5b"
)

G2B_SEMANTIC_RESULT_IDENTITY = (
    "sha256:"
    "4afa59595084a5cf4065dcb38e4216f"
    "bd5916cb507a52ec3186bae403dad7393"
)

G2B_ARTIFACT_IDENTITY = (
    "sha256:"
    "2b1fe1fa2fb312d3a1271fe7434935e8"
    "b829b723edd647ab0ebb24371daec31f"
)

G2B_ARTIFACT_SHA256 = (
    "2b1fe1fa2fb312d3a1271fe7434935e8"
    "b829b723edd647ab0ebb24371daec31f"
)

STRATEGY_IDS = (
    "STRAT_G1_0001_V1",
    "STRAT_G1_0013_V1",
    "STRAT_G1_0002_V1",
    "STRAT_G1_0016_V1",
    "STRAT_G1_0019_V1",
    "STRAT_G1_0024_V1",
    "STRAT_G1_0027_V1",
    "STRAT_G1_0023_V1",
    "STRAT_G1_0022_V1",
)

LEDGER_IDENTITIES = (
    (
        "STRAT_G1_0001_V1",
        "sha256:e9f9985b2d2bcd8895ea2ae6a78a14ea"
        "fd8c78f7fde0965c4a19591bd08942f3",
    ),
    (
        "STRAT_G1_0013_V1",
        "sha256:88823b7f068cb3a7a500f66b026bbf70"
        "9482dea32f5e4d23a1fb9ba85700628c",
    ),
    (
        "STRAT_G1_0002_V1",
        "sha256:5ea839fda066d9b8116f2fe9f2833253"
        "06d841b9f51e8d9a013df751c805ed5b",
    ),
    (
        "STRAT_G1_0016_V1",
        "sha256:1914ec65262203981fab756fcb4a4102e"
        "dc8ef2c46e3e00df798f60f9a353911",
    ),
    (
        "STRAT_G1_0019_V1",
        "sha256:4012627caa347c74b5254e308b7ebcb9"
        "9f0e617ea180f152f9fd06f4081e981e",
    ),
    (
        "STRAT_G1_0024_V1",
        "sha256:27c5edfc8336cb55550d812d75515640"
        "4fe9e074fcb02c42c96e9b6a263f7271",
    ),
    (
        "STRAT_G1_0027_V1",
        "sha256:d979bece61f5c10d116b665eb367940d"
        "f1d34439a6f06c8b8a0bfe70fb2c3aeb",
    ),
    (
        "STRAT_G1_0023_V1",
        "sha256:0daad5d5e42ee818772b1cee9b2ce7e4"
        "b03286ced99aa252d3b576ffdc8a909d",
    ),
    (
        "STRAT_G1_0022_V1",
        "sha256:20f034d347a6caf6050787b951c7fc6b"
        "f9982fac4fa08b61bd8a84c7a6b40e13",
    ),
)

FROZEN_SOURCE_ROW_COUNT = 584_914
TARGET_RISK_FRACTION = Decimal("0.001")
AUTHORIZED_CODE_COMMIT = "a" * 40

PRODUCTION_DESTINATION = Path(
    "results/strategy_research/generation_2b/"
    "trade_level_sizing_replay.json"
)

G2B_ARTIFACT_PATH = Path(
    "results/strategy_research/generation_2b/"
    "corrected_execution_result.json"
)

G2C_PRODUCTION_DESTINATION = Path(
    "results/strategy_research/generation_2c/"
    "portfolio_feasibility_result.json"
)

TOP_LEVEL_FIELDS = frozenset(
    {
        "contract_version",
        "replay_authority_identity",
        "authorized_code_commit",
        "generation2b_execution_manifest_identity",
        "generation2a_normalized_result_identity",
        "generation2b_phase2b_batch_result_identity",
        "generation2b_sizing_evaluator_code_identity",
        "generation2b_semantic_result_identity",
        "generation2b_artifact_identity",
        "generation2b_artifact_sha256",
        "target_risk_fraction",
        "decimal_context",
        "strategy_hypothesis_ids",
        "ledger_identities",
        "trade_count",
        "trades",
        "semantic_result_identity",
    }
)

TRADE_FIELDS = frozenset(
    {
        "strategy_id",
        "source_ledger_identity",
        "source_row_index",
        "signal_timestamp",
        "entry_timestamp",
        "exit_timestamp",
        "entry_price",
        "atr_at_signal",
        "atr_fraction",
        "position_multiplier",
    }
)

RECONCILIATION_FIELDS = (
    "trade_count",
    "minimum_position_multiplier",
    "maximum_position_multiplier",
    "mean_position_multiplier",
    "median_position_multiplier",
    "minimum_atr_fraction",
    "maximum_atr_fraction",
    "mean_atr_fraction",
    "median_atr_fraction",
)


def _module():
    from src.research.strategy import (
        generation2b_trade_level_sizing_replay,
    )

    return generation2b_trade_level_sizing_replay


def _frozen_context() -> Context:
    context = Context(
        prec=28,
        rounding=ROUND_HALF_EVEN,
        Emin=-999999,
        Emax=999999,
        capitals=1,
        clamp=0,
    )
    context.traps[InvalidOperation] = True
    context.traps[DivisionByZero] = True
    context.traps[Overflow] = True
    context.traps[Underflow] = False
    context.traps[Subnormal] = False
    context.traps[Inexact] = False
    context.traps[Rounded] = False
    context.traps[Clamped] = False
    context.traps[FloatOperation] = False
    context.clear_flags()
    return context


def _authority(module, **changes):
    values = {
        "replay_authority_identity": REPLAY_AUTHORITY_IDENTITY,
        "generation2b_execution_manifest_identity": (
            G2B_EXECUTION_MANIFEST_IDENTITY
        ),
        "generation2a_normalized_result_identity": (
            G2A_NORMALIZED_RESULT_IDENTITY
        ),
        "generation2b_phase2b_batch_result_identity": (
            PHASE2B_BATCH_RESULT_IDENTITY
        ),
        "generation2b_sizing_evaluator_code_identity": (
            G2B_SIZING_EVALUATOR_CODE_IDENTITY
        ),
        "generation2b_semantic_result_identity": (
            G2B_SEMANTIC_RESULT_IDENTITY
        ),
        "generation2b_artifact_identity": G2B_ARTIFACT_IDENTITY,
        "generation2b_artifact_sha256": G2B_ARTIFACT_SHA256,
        "target_risk_fraction": "0.001",
        "strategy_hypothesis_ids": STRATEGY_IDS,
        "ledger_identities": LEDGER_IDENTITIES,
        "source_row_count": FROZEN_SOURCE_ROW_COUNT,
    }
    values.update(changes)
    return module.Generation2BTradeLevelSizingReplayAuthority(**values)


def _source_row(
    module,
    strategy_index: int = 0,
    row_index: int = 0,
    **changes,
):
    strategy_id, ledger_identity = LEDGER_IDENTITIES[strategy_index]
    values = {
        "strategy_id": strategy_id,
        "source_ledger_identity": ledger_identity,
        "source_row_index": row_index,
        "signal_timestamp": "2020-01-01T00:00:00",
        "entry_timestamp": "2020-01-01T00:01:00",
        "exit_timestamp": "2020-01-01T00:02:00",
        "entry_price": "100",
        "atr_at_signal": "3",
        "gross_price_return": "0.03",
        "gross_barrier_return": "1",
    }
    values.update(changes)
    return module.Generation2BTradeLevelSizingSourceRow(**values)


def _fixture_ledgers(module):
    return {
        strategy_id: (
            _source_row(
                module,
                strategy_index=index,
                row_index=0,
                signal_timestamp=f"2020-01-{index + 1:02d}T00:00:00",
                entry_timestamp=f"2020-01-{index + 1:02d}T00:01:00",
                exit_timestamp=f"2020-01-{index + 1:02d}T00:02:00",
            ),
        )
        for index, strategy_id in enumerate(STRATEGY_IDS)
    }


def _expected_aggregates(module, ledgers):
    items = []

    for strategy_id in STRATEGY_IDS:
        fractions = []
        multipliers = []

        for row in ledgers[strategy_id]:
            with localcontext(_frozen_context()):
                fraction = (
                    Decimal(row.atr_at_signal)
                    / Decimal(row.entry_price)
                )
                multiplier = Decimal("0.001") / fraction
            fractions.append(fraction)
            multipliers.append(multiplier)

        def mean(values):
            with localcontext(_frozen_context()):
                return sum(values, Decimal(0)) / Decimal(len(values))

        def median(values):
            ordered = sorted(values)
            middle = len(ordered) // 2
            if len(ordered) % 2:
                return ordered[middle]
            with localcontext(_frozen_context()):
                return (
                    ordered[middle - 1] + ordered[middle]
                ) / Decimal(2)

        items.append(
            module.Generation2BTradeLevelSizingReplayReconciliation(
                strategy_id=strategy_id,
                trade_count=len(ledgers[strategy_id]),
                minimum_position_multiplier=str(min(multipliers)),
                maximum_position_multiplier=str(max(multipliers)),
                mean_position_multiplier=str(mean(multipliers)),
                median_position_multiplier=str(median(multipliers)),
                minimum_atr_fraction=str(min(fractions)),
                maximum_atr_fraction=str(max(fractions)),
                mean_atr_fraction=str(mean(fractions)),
                median_atr_fraction=str(median(fractions)),
                reconciled=True,
            )
        )

    return tuple(items)


def _replay(module, *, ledgers=None, authority=None, reconciliations=None):
    selected_ledgers = (
        _fixture_ledgers(module)
        if ledgers is None
        else ledgers
    )
    selected_reconciliations = (
        _expected_aggregates(module, selected_ledgers)
        if reconciliations is None
        else reconciliations
    )
    return module.replay_generation2b_trade_level_sizing(
        authority=(
            _authority(module)
            if authority is None
            else authority
        ),
        authorized_code_commit=AUTHORIZED_CODE_COMMIT,
        ledgers=selected_ledgers,
        expected_reconciliation=selected_reconciliations,
        enforce_production_inventory=False,
    )


def test_public_replay_surface_is_frozen() -> None:
    module = _module()

    for name in (
        "Generation2BTradeLevelSizingReplayAuthority",
        "Generation2BTradeLevelSizingSourceRow",
        "Generation2BTradeLevelSizingReplayTrade",
        "Generation2BTradeLevelSizingReplayReconciliation",
        "Generation2BTradeLevelSizingReplayResult",
        "Generation2BTradeLevelSizingReplayPublicationResult",
        "replay_generation2b_trade_level_sizing",
        "compute_generation2b_trade_level_sizing_replay_identity",
        "serialize_generation2b_trade_level_sizing_replay",
        "compute_generation2b_trade_level_sizing_replay_artifact_identity",
        "publish_generation2b_trade_level_sizing_replay",
    ):
        assert hasattr(module, name)


def test_frozen_authority_constants_are_exact() -> None:
    module = _module()

    assert module.GENERATION2B_REPLAY_AUTHORITY_IDENTITY == (
        REPLAY_AUTHORITY_IDENTITY
    )
    assert module.GENERATION2B_REPLAY_TARGET_RISK_FRACTION == "0.001"
    assert module.GENERATION2B_REPLAY_SOURCE_ROW_COUNT == 584_914
    assert module.GENERATION2B_REPLAY_STRATEGY_IDS == STRATEGY_IDS
    assert module.GENERATION2B_REPLAY_LEDGER_IDENTITIES == (
        LEDGER_IDENTITIES
    )
    assert module.GENERATION2B_REPLAY_OUTPUT_PATH == (
        PRODUCTION_DESTINATION
    )


def test_frozen_decimal_context_is_exact() -> None:
    module = _module()
    context = module.generation2b_replay_decimal_context()

    assert context.prec == 28
    assert context.rounding == ROUND_HALF_EVEN
    assert context.Emin == -999999
    assert context.Emax == 999999
    assert context.capitals == 1
    assert context.clamp == 0
    assert context.traps[InvalidOperation] is True
    assert context.traps[DivisionByZero] is True
    assert context.traps[Overflow] is True
    for signal in (
        Underflow,
        Subnormal,
        Inexact,
        Rounded,
        Clamped,
        FloatOperation,
    ):
        assert context.traps[signal] is False
    assert not any(context.flags.values())


@pytest.mark.parametrize(
    "field,value",
    [
        ("replay_authority_identity", "sha256:" + "1" * 64),
        (
            "generation2b_execution_manifest_identity",
            "sha256:" + "2" * 64,
        ),
        (
            "generation2a_normalized_result_identity",
            "sha256:" + "3" * 64,
        ),
        (
            "generation2b_phase2b_batch_result_identity",
            "sha256:" + "4" * 64,
        ),
        (
            "generation2b_sizing_evaluator_code_identity",
            "sha256:" + "5" * 64,
        ),
        (
            "generation2b_semantic_result_identity",
            "sha256:" + "6" * 64,
        ),
        ("generation2b_artifact_identity", "sha256:" + "7" * 64),
        ("generation2b_artifact_sha256", "8" * 64),
        ("target_risk_fraction", "0.002"),
    ],
)
def test_wrong_authority_rejected_before_replay(
    field: str,
    value,
    monkeypatch,
) -> None:
    module = _module()
    called = False

    def forbidden(*args, **kwargs):
        nonlocal called
        called = True
        raise AssertionError("scientific sizing must not execute")

    monkeypatch.setattr(
        module,
        "evaluate_generation2b_sizing_trade",
        forbidden,
    )

    with pytest.raises(ValueError):
        _authority(module, **{field: value})

    assert called is False


@pytest.mark.parametrize(
    "ledger_identities",
    [
        LEDGER_IDENTITIES[:-1],
        LEDGER_IDENTITIES + (("EXTRA", "sha256:" + "9" * 64),),
        tuple(reversed(LEDGER_IDENTITIES)),
        (
            (LEDGER_IDENTITIES[0][0], "sha256:" + "a" * 64),
            *LEDGER_IDENTITIES[1:],
        ),
    ],
)
def test_ledger_authority_must_be_exact(ledger_identities) -> None:
    module = _module()

    with pytest.raises(ValueError):
        _authority(module, ledger_identities=ledger_identities)


def test_strategy_family_must_be_exact() -> None:
    module = _module()

    with pytest.raises(ValueError):
        _authority(
            module,
            strategy_hypothesis_ids=tuple(reversed(STRATEGY_IDS)),
        )


def test_production_source_row_count_is_frozen() -> None:
    module = _module()

    assert _authority(module).source_row_count == FROZEN_SOURCE_ROW_COUNT
    with pytest.raises(ValueError):
        _authority(module, source_row_count=FROZEN_SOURCE_ROW_COUNT - 1)


def test_source_row_provenance_is_exact_and_zero_based() -> None:
    module = _module()
    row = _source_row(module)

    assert row.strategy_id == STRATEGY_IDS[0]
    assert row.source_ledger_identity == LEDGER_IDENTITIES[0][1]
    assert row.source_row_index == 0
    assert row.signal_timestamp == "2020-01-01T00:00:00"
    assert row.entry_timestamp == "2020-01-01T00:01:00"
    assert row.exit_timestamp == "2020-01-01T00:02:00"
    assert row.entry_price == "100"
    assert row.atr_at_signal == "3"

    with pytest.raises(ValueError):
        _source_row(module, row_index=-1)


def test_source_order_is_strategy_then_original_row_order() -> None:
    module = _module()
    ledgers = _fixture_ledgers(module)
    ledgers[STRATEGY_IDS[0]] = (
        _source_row(
            module,
            row_index=0,
            signal_timestamp="2020-01-01T02:00:00",
            entry_timestamp="2020-01-01T02:01:00",
            exit_timestamp="2020-01-01T02:02:00",
        ),
        _source_row(
            module,
            row_index=1,
            signal_timestamp="2020-01-01T01:00:00",
            entry_timestamp="2020-01-01T01:01:00",
            exit_timestamp="2020-01-01T01:02:00",
        ),
    )

    result = _replay(module, ledgers=ledgers)
    first_two = result.trades[:2]

    assert tuple(item.source_row_index for item in first_two) == (0, 1)
    assert first_two[0].signal_timestamp > first_two[1].signal_timestamp


def test_source_row_reorder_and_index_gaps_are_rejected() -> None:
    module = _module()
    ledgers = _fixture_ledgers(module)
    ledgers[STRATEGY_IDS[0]] = (
        _source_row(module, row_index=1),
        _source_row(module, row_index=0),
    )

    with pytest.raises(ValueError):
        _replay(module, ledgers=ledgers)


def test_replay_ignores_ambient_decimal_context() -> None:
    module = _module()

    baseline = _replay(module)
    ambient = getcontext().copy()

    try:
        getcontext().prec = 7
        getcontext().rounding = ROUND_DOWN
        getcontext().traps[Inexact] = True
        observed = _replay(module)
    finally:
        getcontext().prec = ambient.prec
        getcontext().rounding = ambient.rounding
        getcontext().traps.update(ambient.traps)
        getcontext().clear_flags()

    assert observed == baseline
    assert observed.semantic_result_identity == (
        baseline.semantic_result_identity
    )


def test_decimal_flags_are_cleared_before_every_trade(monkeypatch) -> None:
    module = _module()
    observed_inexact_flags = []
    original = module.evaluate_generation2b_sizing_trade

    def observing_evaluator(trade):
        observed_inexact_flags.append(getcontext().flags[Inexact])
        result = original(trade)
        Decimal(1) / Decimal(3)
        return result

    monkeypatch.setattr(
        module,
        "evaluate_generation2b_sizing_trade",
        observing_evaluator,
    )

    _replay(module)

    assert observed_inexact_flags
    assert observed_inexact_flags == [False] * len(observed_inexact_flags)


def test_exact_decimal_formula_has_no_quantization_or_cap() -> None:
    module = _module()
    ledgers = _fixture_ledgers(module)
    ledgers[STRATEGY_IDS[0]] = (
        _source_row(
            module,
            entry_price="123456789.123456789",
            atr_at_signal="0.000000123456789",
        ),
    )

    result = _replay(module, ledgers=ledgers)
    trade = result.trades[0]

    with localcontext(_frozen_context()):
        expected_fraction = (
            Decimal("0.000000123456789")
            / Decimal("123456789.123456789")
        )
        expected_multiplier = (
            Decimal("0.001") / expected_fraction
        )

    assert trade.atr_fraction == str(expected_fraction)
    assert trade.position_multiplier == str(expected_multiplier)
    assert Decimal(trade.position_multiplier) > Decimal("1000000")


def test_unfavorable_and_duplicate_rows_are_preserved() -> None:
    module = _module()
    ledgers = _fixture_ledgers(module)
    first = _source_row(
        module,
        row_index=0,
        gross_price_return="-0.03",
        gross_barrier_return="-1",
    )
    duplicate = replace(first, source_row_index=1)
    ledgers[STRATEGY_IDS[0]] = (first, duplicate)

    result = _replay(module, ledgers=ledgers)
    selected = tuple(
        trade
        for trade in result.trades
        if trade.strategy_id == STRATEGY_IDS[0]
    )

    assert len(selected) == 2
    assert tuple(item.source_row_index for item in selected) == (0, 1)
    assert selected[0].position_multiplier == selected[1].position_multiplier


@pytest.mark.parametrize(
    "changes",
    [
        {"entry_price": "NaN"},
        {"entry_price": "Infinity"},
        {"entry_price": "0"},
        {"entry_price": "-1"},
        {"atr_at_signal": "NaN"},
        {"atr_at_signal": "Infinity"},
        {"atr_at_signal": "0"},
        {"atr_at_signal": "-1"},
        {"signal_timestamp": "not-a-timestamp"},
        {"signal_timestamp": "2020-01-01T00:00:01"},
        {"entry_timestamp": "2020-01-01T00:00:00"},
        {"source_ledger_identity": "sha256:" + "f" * 64},
    ],
)
def test_invalid_source_row_fails_without_repair(changes) -> None:
    module = _module()

    with pytest.raises((TypeError, ValueError)):
        _source_row(module, **changes)


def test_trade_and_replay_result_carriers_are_immutable() -> None:
    module = _module()
    result = _replay(module)
    trade = result.trades[0]

    with pytest.raises(FrozenInstanceError):
        trade.source_row_index = 99
    with pytest.raises(FrozenInstanceError):
        result.trade_count = 0

    assert isinstance(result.trades, tuple)
    assert isinstance(result.reconciliation, tuple)


def test_trade_result_has_exact_contract_fields() -> None:
    module = _module()
    trade_type = module.Generation2BTradeLevelSizingReplayTrade

    assert frozenset(trade_type.__dataclass_fields__) == TRADE_FIELDS


def test_replay_result_exposes_complete_immutable_boundary() -> None:
    module = _module()
    result = _replay(module)

    for field in (
        "replay_authority_identity",
        "authorized_code_commit",
        "generation2b_semantic_result_identity",
        "generation2b_artifact_identity",
        "strategy_hypothesis_ids",
        "ledger_identities",
        "trade_count",
        "trades",
        "reconciliation",
        "semantic_result_identity",
    ):
        assert field in result.__dataclass_fields__


def test_reconciliation_fields_are_exact_and_complete() -> None:
    module = _module()
    reconciliation_type = (
        module.Generation2BTradeLevelSizingReplayReconciliation
    )
    observed = frozenset(reconciliation_type.__dataclass_fields__)

    assert observed == frozenset(
        ("strategy_id", *RECONCILIATION_FIELDS, "reconciled")
    )


def test_reconciliation_mismatch_fails_before_publication(
    tmp_path: Path,
    monkeypatch,
) -> None:
    module = _module()
    ledgers = _fixture_ledgers(module)
    expected = _expected_aggregates(module, ledgers)
    wrong = (
        replace(expected[0], mean_position_multiplier="999"),
        *expected[1:],
    )
    mutated = False

    def forbidden_write(*args, **kwargs):
        nonlocal mutated
        mutated = True
        raise AssertionError("filesystem must remain untouched")

    monkeypatch.setattr(module.os, "link", forbidden_write)

    with pytest.raises(ValueError):
        _replay(module, ledgers=ledgers, reconciliations=wrong)

    assert mutated is False
    assert not (tmp_path / "trade_level_sizing_replay.json").exists()


def test_replay_is_deterministic_across_allocations() -> None:
    module = _module()
    left = _replay(module)
    right = _replay(module, ledgers=dict(_fixture_ledgers(module)))

    assert left == right
    assert left.semantic_result_identity == right.semantic_result_identity


@pytest.mark.parametrize(
    "field,value",
    [
        ("source_row_index", 1),
        ("signal_timestamp", "2019-12-31T23:59:00"),
        ("entry_price", "101"),
        ("atr_at_signal", "4"),
        ("atr_fraction", "0.04"),
        ("position_multiplier", "0.025"),
        ("source_ledger_identity", "sha256:" + "e" * 64),
    ],
)
def test_semantic_identity_changes_with_scientific_content(
    field: str,
    value,
) -> None:
    module = _module()
    result = _replay(module)
    changed_trade = replace(result.trades[0], **{field: value})
    changed = replace(
        result,
        trades=(changed_trade, *result.trades[1:]),
        semantic_result_identity="sha256:" + "0" * 64,
    )

    observed = (
        module.compute_generation2b_trade_level_sizing_replay_identity(
            changed
        )
    )

    assert observed != result.semantic_result_identity


def test_semantic_identity_ignores_mapping_insertion_history() -> None:
    module = _module()
    result = _replay(module)
    forward = module.generation2b_trade_level_sizing_replay_preimage(result)
    reverse = dict(reversed(tuple(forward.items())))

    left = json.dumps(
        forward,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    right = json.dumps(
        reverse,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

    assert left == right


def test_canonical_serialization_and_exact_artifact_fields() -> None:
    module = _module()
    result = _replay(module)
    serialized = (
        module.serialize_generation2b_trade_level_sizing_replay(result)
    )
    document = json.loads(serialized)

    assert serialized == (
        json.dumps(
            document,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
        ).encode("utf-8")
        + b"\n"
    )
    assert frozenset(document) == TOP_LEVEL_FIELDS
    assert all(
        frozenset(trade) == TRADE_FIELDS
        for trade in document["trades"]
    )
    assert not any(
        field in document
        for field in (
            "created_at",
            "hostname",
            "username",
            "pid",
            "working_directory",
            "temporary_path",
        )
    )


def test_artifact_identity_hashes_exact_serialized_bytes() -> None:
    module = _module()
    serialized = b'{"contract_version":1}\n'

    observed = (
        module.compute_generation2b_trade_level_sizing_replay_artifact_identity(
            serialized
        )
    )

    assert observed == "sha256:" + hashlib.sha256(serialized).hexdigest()
    assert (
        module.compute_generation2b_trade_level_sizing_replay_artifact_identity(
            serialized + b" "
        )
        != observed
    )


def test_semantic_and_artifact_identities_are_distinct() -> None:
    module = _module()
    result = _replay(module)
    serialized = (
        module.serialize_generation2b_trade_level_sizing_replay(result)
    )
    artifact_identity = (
        module.compute_generation2b_trade_level_sizing_replay_artifact_identity(
            serialized
        )
    )

    assert result.semantic_result_identity != artifact_identity


def test_invalid_semantic_identity_causes_zero_filesystem_mutation(
    tmp_path: Path,
    monkeypatch,
) -> None:
    module = _module()
    result = replace(
        _replay(module),
        semantic_result_identity="sha256:" + "0" * 64,
    )
    mutated = False

    def forbidden(*args, **kwargs):
        nonlocal mutated
        mutated = True
        raise AssertionError("filesystem mutation is forbidden")

    monkeypatch.setattr(module.Path, "mkdir", forbidden)

    with pytest.raises(ValueError):
        module.publish_generation2b_trade_level_sizing_replay(
            result,
            results_root=tmp_path,
        )

    assert mutated is False


def test_publication_destination_is_canonical(tmp_path: Path) -> None:
    module = _module()
    result = _replay(module)
    published = module.publish_generation2b_trade_level_sizing_replay(
        result,
        results_root=tmp_path,
    )

    assert published.output_path == (
        tmp_path
        / "strategy_research/generation_2b/"
        "trade_level_sizing_replay.json"
    )


def test_identical_publication_is_idempotent(tmp_path: Path) -> None:
    module = _module()
    result = _replay(module)

    first = module.publish_generation2b_trade_level_sizing_replay(
        result,
        results_root=tmp_path,
    )
    before = first.output_path.read_bytes()
    second = module.publish_generation2b_trade_level_sizing_replay(
        result,
        results_root=tmp_path,
    )

    assert second.published is False
    assert second.output_path.read_bytes() == before
    assert second.semantic_result_identity == first.semantic_result_identity
    assert second.artifact_identity == first.artifact_identity


def test_differing_destination_is_collision_without_overwrite(
    tmp_path: Path,
) -> None:
    module = _module()
    destination = (
        tmp_path
        / "strategy_research/generation_2b/"
        "trade_level_sizing_replay.json"
    )
    destination.parent.mkdir(parents=True)
    destination.write_bytes(b"different\n")

    with pytest.raises(FileExistsError):
        module.publish_generation2b_trade_level_sizing_replay(
            _replay(module),
            results_root=tmp_path,
        )

    assert destination.read_bytes() == b"different\n"


def test_atomic_publication_leaves_no_temporary_file(tmp_path: Path) -> None:
    module = _module()
    published = module.publish_generation2b_trade_level_sizing_replay(
        _replay(module),
        results_root=tmp_path,
    )

    assert published.published is True
    assert published.output_path.exists()
    assert tuple(
        published.output_path.parent.glob(
            ".trade_level_sizing_replay.*.tmp"
        )
    ) == ()


def test_atomic_publication_flushes_and_fsyncs(
    tmp_path: Path,
    monkeypatch,
) -> None:
    module = _module()
    observed_fsyncs = []
    original_fsync = module.os.fsync

    def observing_fsync(fd):
        observed_fsyncs.append(fd)
        return original_fsync(fd)

    monkeypatch.setattr(module.os, "fsync", observing_fsync)

    published = module.publish_generation2b_trade_level_sizing_replay(
        _replay(module),
        results_root=tmp_path,
    )

    assert published.output_path.exists()
    assert observed_fsyncs


def test_publication_never_mutates_frozen_inputs(tmp_path: Path) -> None:
    module = _module()
    g2b_before = G2B_ARTIFACT_PATH.read_bytes()
    ledgers_before = {
        path: hashlib.sha256(path.read_bytes()).hexdigest()
        for path in Path(
            "results/strategy_research/phase_2b/"
            "e5376b7e3890bf3663910f5344f0f632857f0ccbfce650ff9efa906b507d8abc/"
            "trade_ledgers"
        ).glob("*.csv")
    }

    module.publish_generation2b_trade_level_sizing_replay(
        _replay(module),
        results_root=tmp_path,
    )

    assert G2B_ARTIFACT_PATH.read_bytes() == g2b_before
    assert {
        path: hashlib.sha256(path.read_bytes()).hexdigest()
        for path in ledgers_before
    } == ledgers_before


def test_red_contract_does_not_create_production_artifacts() -> None:
    assert not PRODUCTION_DESTINATION.exists()
    assert not G2C_PRODUCTION_DESTINATION.exists()
