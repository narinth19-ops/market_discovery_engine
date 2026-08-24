# Strategy Research Phase 1 scope

Status: **COMPLETE — FIXED HYPOTHESES SPECIFIED**

## Scientific boundary

Generation 1 established selection-affected historical conditional market
properties. This phase translates nine representative properties into
executable strategy hypotheses. An edge and a strategy are separate objects:
timing, execution, overlap, costs, and capital constraints can invalidate a
strategy without changing the historical edge record.

This phase does not calculate strategy PnL, optimize any parameter, rerun
discovery, inspect future-confirmation outcomes, change the 374-member family,
or execute D37 remediation.

## Recovered historical authority

The S04 validation run binds the 12 annual observation partitions for
2015–2026 and the 374 significant candidate cohort. Direct inspection of those
historical observation artifacts establishes:

- instrument/source frame: XAUUSD HistData one-minute bars;
- event: close above the previous bar high (`signal_name=breakout`);
- event direction: `+1`, describing the breakout event;
- economic outcome direction: short (`trade_direction=-1`);
- entry reference used by the outcome generator: condition-bar close;
- outcome: symmetric 1-ATR take-profit and stop-loss, maximum 10 bars;
- both barriers in one bar: conservatively `both_hit_assume_sl`;
- encoded outcome: `+1` take profit, `-1` stop loss/both-hit, `0` timeout;
- candidate mask: exact conjunction of `dimension=value` predicates after
  historical walk-forward transformation.

The distinction between event direction and economic direction is normative
for this translation. The earlier triage descriptions are corrected to avoid
mischaracterizing the outcome as a forward close return.

## Authority lineage

Each hypothesis retains its `EDGE_G1_*`, existing cluster, canonical pattern,
source count, and source-set identity from the representative-edge registry.
The source-set identity hashes the sorted S04 candidate names selected through
S02 canonical-pattern lineage. Exact raw names, yearly metrics, support, and
parent context remain in the existing triage and source artifacts.

## Phase boundary

Phase 1 freezes semantics only. Phase 2 may evaluate the fixed hypotheses
chronologically with realistic costs. It must report selection provenance and
must not be described as independent confirmation.
