from __future__ import annotations

from dataclasses import FrozenInstanceError, replace
from decimal import Decimal, localcontext
import hashlib
from pathlib import Path

import pytest

from src.research.strategy import (
    generation2b_trade_level_sizing_replay as replay_module,
)


EXECUTION_RELEASE_AUTHORITY_IDENTITY = (
    "sha256:"
    "5295da97f54d18f8d9fdc648d6bfcc57"
    "b6a6ddc0a207781617612b632a685e81"
)
SCIENTIFIC_REPLAY_CODE_COMMIT = (
    "f07f15abfe4c3fdd16134bbaeba893fca18cf5db"
)
REPLAY_AUTHORITY_IDENTITY = (
    "sha256:"
    "0da17b25695ea103e578d2678762297d"
    "f9bc34a4c082ad7155490008da61ac6f"
)
G2B_SEMANTIC_IDENTITY = (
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
EXECUTION_MANIFEST_IDENTITY = (
    "sha256:"
    "d9b48ce549102049cace185852ae1a926"
    "c0eb604b92d40854bdb76c9888a3cfc"
)
G2A_RESULT_IDENTITY = (
    "sha256:"
    "6f3fe56780e5b203bf7bc7034561859d"
    "961bede85a342ce871b38a6cbf4517e9"
)
PHASE2B_RESULT_IDENTITY = (
    "sha256:"
    "c4f72c963e320bc6a5e4c0c910519d5"
    "3af61667a315705fe19019ed700fb8ed0"
)
SIZING_EVALUATOR_IDENTITY = (
    "sha256:"
    "a6fd8d72e6a286064349ada84fee0fe5"
    "71cd5e60dfe149f35caa3511eef33a5b"
)

STRATEGY_IDS = replay_module.GENERATION2B_REPLAY_STRATEGY_IDS
LEDGER_IDENTITIES = replay_module.GENERATION2B_REPLAY_LEDGER_IDENTITIES
SOURCE_ROW_COUNT = 584_914
PER_LEDGER_ROW_COUNTS = (
    ("STRAT_G1_0001_V1", 59_448),
    ("STRAT_G1_0013_V1", 82_522),
    ("STRAT_G1_0002_V1", 29_376),
    ("STRAT_G1_0016_V1", 64_972),
    ("STRAT_G1_0019_V1", 55_933),
    ("STRAT_G1_0024_V1", 18_403),
    ("STRAT_G1_0027_V1", 87_177),
    ("STRAT_G1_0023_V1", 75_985),
    ("STRAT_G1_0022_V1", 111_098),
)

DECIMAL_CONTEXT_AUTHORITY = (
    ("precision", 28),
    ("rounding", "ROUND_HALF_EVEN"),
    ("emin", -999999),
    ("emax", 999999),
    ("capitals", 1),
    ("clamp", 0),
    ("flags_clear_scope", "before_each_trade"),
    (
        "traps",
        (
            ("InvalidOperation", True),
            ("DivisionByZero", True),
            ("Overflow", True),
            ("Underflow", False),
            ("Subnormal", False),
            ("Inexact", False),
            ("Rounded", False),
            ("Clamped", False),
            ("FloatOperation", False),
        ),
    ),
)

PRODUCTION_DESTINATION = Path(
    "results/strategy_research/generation_2b/"
    "trade_level_sizing_replay.json"
)
G2B_ARTIFACT_PATH = Path(
    "results/strategy_research/generation_2b/"
    "corrected_execution_result.json"
)
G2C_DESTINATION = Path(
    "results/strategy_research/generation_2c/"
    "portfolio_feasibility_result.json"
)
ORCHESTRATION_COMMIT = "b" * 40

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
        generation2b_trade_level_sizing_replay_execution_release,
    )

    return generation2b_trade_level_sizing_replay_execution_release


def _authority(module, **changes):
    values = {
        "execution_release_authority_identity": (
            EXECUTION_RELEASE_AUTHORITY_IDENTITY
        ),
        "scientific_replay_code_commit": SCIENTIFIC_REPLAY_CODE_COMMIT,
        "replay_authority_identity": REPLAY_AUTHORITY_IDENTITY,
        "generation2b_semantic_result_identity": G2B_SEMANTIC_IDENTITY,
        "generation2b_artifact_identity": G2B_ARTIFACT_IDENTITY,
        "generation2b_artifact_sha256": G2B_ARTIFACT_SHA256,
        "generation2b_execution_manifest_identity": (
            EXECUTION_MANIFEST_IDENTITY
        ),
        "generation2a_normalized_result_identity": G2A_RESULT_IDENTITY,
        "generation2b_phase2b_batch_result_identity": (
            PHASE2B_RESULT_IDENTITY
        ),
        "generation2b_sizing_evaluator_code_identity": (
            SIZING_EVALUATOR_IDENTITY
        ),
        "target_risk_fraction": "0.001",
        "strategy_hypothesis_ids": STRATEGY_IDS,
        "ledger_identities": LEDGER_IDENTITIES,
        "per_ledger_row_counts": PER_LEDGER_ROW_COUNTS,
        "source_row_count": SOURCE_ROW_COUNT,
        "decimal_context_authority": DECIMAL_CONTEXT_AUTHORITY,
        "production_destination": PRODUCTION_DESTINATION,
    }
    values.update(changes)
    return module.Generation2BTradeLevelSizingReplayExecutionReleaseAuthority(
        **values
    )


def _row(strategy_index: int, row_index: int = 0, **changes):
    strategy_id, ledger_identity = LEDGER_IDENTITIES[strategy_index]
    values = {
        "strategy_id": strategy_id,
        "source_ledger_identity": ledger_identity,
        "source_row_index": row_index,
        "signal_timestamp": f"2020-01-{strategy_index + 1:02d}T00:00:00",
        "entry_timestamp": f"2020-01-{strategy_index + 1:02d}T00:01:00",
        "exit_timestamp": f"2020-01-{strategy_index + 1:02d}T00:02:00",
        "entry_price": "100",
        "atr_at_signal": "3",
        "gross_price_return": "0.03",
        "gross_barrier_return": "1",
    }
    values.update(changes)
    return replay_module.Generation2BTradeLevelSizingSourceRow(**values)


def _ledgers():
    return {
        strategy_id: (_row(index),)
        for index, strategy_id in enumerate(STRATEGY_IDS)
    }


def _mean(values):
    with localcontext(replay_module.generation2b_replay_decimal_context()):
        return sum(values, Decimal(0)) / Decimal(len(values))


def _median(values):
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[middle]
    with localcontext(replay_module.generation2b_replay_decimal_context()):
        return (ordered[middle - 1] + ordered[middle]) / Decimal(2)


def _reconciliation(ledgers):
    items = []
    for strategy_id in STRATEGY_IDS:
        fractions = []
        multipliers = []
        for row in ledgers[strategy_id]:
            with localcontext(
                replay_module.generation2b_replay_decimal_context()
            ):
                fraction = (
                    Decimal(row.atr_at_signal) / Decimal(row.entry_price)
                )
                multiplier = Decimal("0.001") / fraction
            fractions.append(fraction)
            multipliers.append(multiplier)
        items.append(
            replay_module.Generation2BTradeLevelSizingReplayReconciliation(
                strategy_id=strategy_id,
                trade_count=len(fractions),
                minimum_position_multiplier=str(min(multipliers)),
                maximum_position_multiplier=str(max(multipliers)),
                mean_position_multiplier=str(_mean(multipliers)),
                median_position_multiplier=str(_median(multipliers)),
                minimum_atr_fraction=str(min(fractions)),
                maximum_atr_fraction=str(max(fractions)),
                mean_atr_fraction=str(_mean(fractions)),
                median_atr_fraction=str(_median(fractions)),
                reconciled=True,
            )
        )
    return tuple(items)


def _execute(module, tmp_path, **changes):
    ledgers = changes.pop("ledgers", _ledgers())
    expected = changes.pop(
        "expected_reconciliation",
        _reconciliation(ledgers),
    )
    values = {
        "authority": _authority(module),
        "authorized_release_orchestration_commit": ORCHESTRATION_COMMIT,
        "ledgers": ledgers,
        "expected_reconciliation": expected,
        "results_root": tmp_path,
        "enforce_production_inventory": False,
    }
    values.update(changes)
    return module.execute_generation2b_trade_level_sizing_replay_release(
        **values
    )


def test_execution_release_public_surface_is_frozen() -> None:
    module = _module()

    assert hasattr(
        module,
        "Generation2BTradeLevelSizingReplayExecutionReleaseAuthority",
    )
    assert hasattr(
        module,
        "Generation2BTradeLevelSizingReplayExecutionReleaseResult",
    )
    assert hasattr(
        module,
        "execute_generation2b_trade_level_sizing_replay_release",
    )


def test_execution_release_constants_are_exact() -> None:
    module = _module()

    assert module.GENERATION2B_REPLAY_EXECUTION_RELEASE_AUTHORITY_IDENTITY == (
        EXECUTION_RELEASE_AUTHORITY_IDENTITY
    )
    assert module.GENERATION2B_REPLAY_SCIENTIFIC_CODE_COMMIT == (
        SCIENTIFIC_REPLAY_CODE_COMMIT
    )
    assert module.GENERATION2B_REPLAY_AUTHORITY_IDENTITY == (
        REPLAY_AUTHORITY_IDENTITY
    )
    assert module.GENERATION2B_REPLAY_OUTPUT_PATH == PRODUCTION_DESTINATION
    assert module.GENERATION2B_REPLAY_SOURCE_ROW_COUNT == SOURCE_ROW_COUNT
    assert module.GENERATION2B_REPLAY_STRATEGY_IDS == STRATEGY_IDS
    assert module.GENERATION2B_REPLAY_LEDGER_IDENTITIES == LEDGER_IDENTITIES


@pytest.mark.parametrize(
    "field,value",
    [
        ("execution_release_authority_identity", "sha256:" + "1" * 64),
        ("scientific_replay_code_commit", "1" * 40),
        ("replay_authority_identity", "sha256:" + "2" * 64),
        (
            "generation2b_semantic_result_identity",
            "sha256:" + "3" * 64,
        ),
        ("generation2b_artifact_identity", "sha256:" + "4" * 64),
        ("generation2b_artifact_sha256", "5" * 64),
        (
            "generation2b_execution_manifest_identity",
            "sha256:" + "6" * 64,
        ),
        (
            "generation2a_normalized_result_identity",
            "sha256:" + "7" * 64,
        ),
        (
            "generation2b_phase2b_batch_result_identity",
            "sha256:" + "8" * 64,
        ),
        (
            "generation2b_sizing_evaluator_code_identity",
            "sha256:" + "9" * 64,
        ),
        ("target_risk_fraction", "0.002"),
        ("source_row_count", SOURCE_ROW_COUNT - 1),
        ("production_destination", Path("alternate.json")),
    ],
)
def test_wrong_authority_fails_before_scientific_replay(
    field,
    value,
    monkeypatch,
) -> None:
    module = _module()
    called = False

    def forbidden(*args, **kwargs):
        nonlocal called
        called = True
        raise AssertionError("scientific replay must not execute")

    monkeypatch.setattr(
        module,
        "replay_generation2b_trade_level_sizing",
        forbidden,
    )

    with pytest.raises(ValueError):
        _authority(module, **{field: value})

    assert called is False


@pytest.mark.parametrize(
    "strategy_ids",
    [STRATEGY_IDS[:-1], STRATEGY_IDS + ("EXTRA",), tuple(reversed(STRATEGY_IDS))],
)
def test_strategy_family_and_order_are_exact(strategy_ids) -> None:
    module = _module()
    with pytest.raises(ValueError):
        _authority(module, strategy_hypothesis_ids=strategy_ids)


@pytest.mark.parametrize(
    "ledger_identities",
    [
        LEDGER_IDENTITIES[:-1],
        LEDGER_IDENTITIES + (("EXTRA", "sha256:" + "a" * 64),),
        tuple(reversed(LEDGER_IDENTITIES)),
        (
            (LEDGER_IDENTITIES[0][0], "sha256:" + "b" * 64),
            *LEDGER_IDENTITIES[1:],
        ),
        (LEDGER_IDENTITIES[0], LEDGER_IDENTITIES[0], *LEDGER_IDENTITIES[2:]),
    ],
)
def test_ledger_authority_is_complete_unique_and_ordered(
    ledger_identities,
) -> None:
    module = _module()
    with pytest.raises(ValueError):
        _authority(module, ledger_identities=ledger_identities)


def test_per_ledger_and_total_row_counts_are_exact() -> None:
    module = _module()
    wrong = (
        (PER_LEDGER_ROW_COUNTS[0][0], PER_LEDGER_ROW_COUNTS[0][1] - 1),
        *PER_LEDGER_ROW_COUNTS[1:],
    )

    with pytest.raises(ValueError):
        _authority(module, per_ledger_row_counts=wrong)

    assert sum(count for _, count in PER_LEDGER_ROW_COUNTS) == SOURCE_ROW_COUNT


@pytest.mark.parametrize(
    "key,value",
    [
        ("precision", 27),
        ("rounding", "ROUND_DOWN"),
        ("emin", -999998),
        ("emax", 999998),
        ("capitals", 0),
        ("clamp", 1),
        ("flags_clear_scope", "before_batch"),
    ],
)
def test_decimal_context_scalar_authority_is_exact(
    key,
    value,
    monkeypatch,
) -> None:
    module = _module()
    context = dict(DECIMAL_CONTEXT_AUTHORITY)
    context[key] = value
    called = False

    def forbidden(*args, **kwargs):
        nonlocal called
        called = True

    monkeypatch.setattr(
        module,
        "replay_generation2b_trade_level_sizing",
        forbidden,
    )

    with pytest.raises(ValueError):
        _authority(
            module,
            decimal_context_authority=tuple(context.items()),
        )

    assert called is False


@pytest.mark.parametrize(
    "trap",
    [
        "InvalidOperation",
        "DivisionByZero",
        "Overflow",
        "Underflow",
        "Subnormal",
        "Inexact",
        "Rounded",
        "Clamped",
        "FloatOperation",
    ],
)
def test_decimal_trap_authority_is_exact(trap) -> None:
    module = _module()
    context = dict(DECIMAL_CONTEXT_AUTHORITY)
    traps = dict(context["traps"])
    traps[trap] = not traps[trap]
    context["traps"] = tuple(traps.items())

    with pytest.raises(ValueError):
        _authority(
            module,
            decimal_context_authority=tuple(context.items()),
        )


def test_release_uses_frozen_replay_and_publication_boundaries(
    tmp_path,
    monkeypatch,
) -> None:
    module = _module()
    replay_calls = []
    publication_calls = []
    real_replay = replay_module.replay_generation2b_trade_level_sizing
    real_publish = replay_module.publish_generation2b_trade_level_sizing_replay

    def observing_replay(*args, **kwargs):
        replay_calls.append((args, kwargs))
        return real_replay(*args, **kwargs)

    def observing_publish(*args, **kwargs):
        publication_calls.append((args, kwargs))
        return real_publish(*args, **kwargs)

    monkeypatch.setattr(
        module,
        "replay_generation2b_trade_level_sizing",
        observing_replay,
    )
    monkeypatch.setattr(
        module,
        "publish_generation2b_trade_level_sizing_replay",
        observing_publish,
    )

    _execute(module, tmp_path)

    assert len(replay_calls) == 1
    assert len(publication_calls) == 1


def test_reconciliation_mismatch_blocks_publication(
    tmp_path,
    monkeypatch,
) -> None:
    module = _module()
    ledgers = _ledgers()
    expected = _reconciliation(ledgers)
    called = False

    def forbidden(*args, **kwargs):
        nonlocal called
        called = True
        raise AssertionError("publication must not execute")

    monkeypatch.setattr(
        module,
        "publish_generation2b_trade_level_sizing_replay",
        forbidden,
    )

    for field in RECONCILIATION_FIELDS:
        changed = replace(
            expected[0],
            **{field: 2 if field == "trade_count" else "999"},
        )
        with pytest.raises(ValueError):
            _execute(
                module,
                tmp_path,
                ledgers=ledgers,
                expected_reconciliation=(changed, *expected[1:]),
            )

    assert called is False


def test_wrong_replay_result_type_blocks_publication(
    tmp_path,
    monkeypatch,
) -> None:
    module = _module()
    published = False
    monkeypatch.setattr(
        module,
        "replay_generation2b_trade_level_sizing",
        lambda *args, **kwargs: object(),
    )

    def forbidden(*args, **kwargs):
        nonlocal published
        published = True

    monkeypatch.setattr(
        module,
        "publish_generation2b_trade_level_sizing_replay",
        forbidden,
    )

    with pytest.raises(TypeError):
        _execute(module, tmp_path)
    assert published is False


def test_semantic_identity_mismatch_blocks_publication(
    tmp_path,
    monkeypatch,
) -> None:
    module = _module()
    ledgers = _ledgers()
    result = replay_module.replay_generation2b_trade_level_sizing(
        authority=replay_module.Generation2BTradeLevelSizingReplayAuthority(
            replay_authority_identity=REPLAY_AUTHORITY_IDENTITY,
            generation2b_execution_manifest_identity=(
                EXECUTION_MANIFEST_IDENTITY
            ),
            generation2a_normalized_result_identity=G2A_RESULT_IDENTITY,
            generation2b_phase2b_batch_result_identity=(
                PHASE2B_RESULT_IDENTITY
            ),
            generation2b_sizing_evaluator_code_identity=(
                SIZING_EVALUATOR_IDENTITY
            ),
            generation2b_semantic_result_identity=G2B_SEMANTIC_IDENTITY,
            generation2b_artifact_identity=G2B_ARTIFACT_IDENTITY,
            generation2b_artifact_sha256=G2B_ARTIFACT_SHA256,
            target_risk_fraction="0.001",
            strategy_hypothesis_ids=STRATEGY_IDS,
            ledger_identities=LEDGER_IDENTITIES,
            source_row_count=SOURCE_ROW_COUNT,
        ),
        authorized_code_commit=ORCHESTRATION_COMMIT,
        ledgers=ledgers,
        expected_reconciliation=_reconciliation(ledgers),
        enforce_production_inventory=False,
    )
    bad = replace(result, semantic_result_identity="sha256:" + "0" * 64)
    published = False
    monkeypatch.setattr(
        module,
        "replay_generation2b_trade_level_sizing",
        lambda *args, **kwargs: bad,
    )

    def forbidden(*args, **kwargs):
        nonlocal published
        published = True

    monkeypatch.setattr(
        module,
        "publish_generation2b_trade_level_sizing_replay",
        forbidden,
    )

    with pytest.raises(ValueError):
        _execute(module, tmp_path)
    assert published is False


def test_serialization_failure_blocks_publication(
    tmp_path,
    monkeypatch,
) -> None:
    module = _module()
    published = False

    def serialization_failure(*args, **kwargs):
        raise ValueError("serialization failure")

    def forbidden(*args, **kwargs):
        nonlocal published
        published = True

    monkeypatch.setattr(
        module,
        "serialize_generation2b_trade_level_sizing_replay",
        serialization_failure,
    )
    monkeypatch.setattr(
        module,
        "publish_generation2b_trade_level_sizing_replay",
        forbidden,
    )

    with pytest.raises(ValueError):
        _execute(module, tmp_path)
    assert published is False


def test_release_result_is_immutable_and_complete(tmp_path) -> None:
    module = _module()
    result = _execute(module, tmp_path)

    assert frozenset(result.__dataclass_fields__) == frozenset(
        {
            "execution_release_authority_identity",
            "replay_result",
            "semantic_result_identity",
            "artifact_identity",
            "output_path",
            "published",
        }
    )
    with pytest.raises(FrozenInstanceError):
        result.published = False


def test_canonical_destination_under_redirected_results_root(tmp_path) -> None:
    module = _module()
    result = _execute(module, tmp_path)

    assert result.output_path == (
        tmp_path
        / "strategy_research/generation_2b/"
        "trade_level_sizing_replay.json"
    )


def test_identical_release_is_idempotent(tmp_path) -> None:
    module = _module()
    first = _execute(module, tmp_path)
    before = first.output_path.read_bytes()
    second = _execute(module, tmp_path)

    assert second.published is False
    assert second.output_path.read_bytes() == before
    assert second.semantic_result_identity == first.semantic_result_identity
    assert second.artifact_identity == first.artifact_identity


def test_differing_destination_is_collision_without_mutation(tmp_path) -> None:
    module = _module()
    destination = (
        tmp_path
        / "strategy_research/generation_2b/"
        "trade_level_sizing_replay.json"
    )
    destination.parent.mkdir(parents=True)
    destination.write_bytes(b"different\n")

    with pytest.raises(FileExistsError):
        _execute(module, tmp_path)

    assert destination.read_bytes() == b"different\n"
    assert tuple(destination.parent.glob("*.json")) == (destination,)


def test_historical_g2b_artifact_is_never_modified(tmp_path) -> None:
    module = _module()
    before = G2B_ARTIFACT_PATH.read_bytes()
    before_hash = hashlib.sha256(before).hexdigest()

    _execute(module, tmp_path)

    assert G2B_ARTIFACT_PATH.read_bytes() == before
    assert hashlib.sha256(G2B_ARTIFACT_PATH.read_bytes()).hexdigest() == (
        before_hash
    )


def test_execution_release_has_no_generation2c_surface() -> None:
    module = _module()

    assert not any(name.startswith("generation2c") for name in vars(module))
    assert not hasattr(module, "invoke_generation2c_production")


def test_production_artifacts_remain_absent_during_red() -> None:
    assert not PRODUCTION_DESTINATION.exists()
    assert not G2C_DESTINATION.exists()
