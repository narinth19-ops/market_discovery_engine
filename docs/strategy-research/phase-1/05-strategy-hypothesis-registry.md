# Fixed strategy-hypothesis registry

## Authority correction

Phase 1 omitted common predicate `atr_regime=high`. The pre-execution audit
found this before event counts or PnL. All source candidates contain it;
restoring it is `AUTHORITY_REPAIR`, not result-driven modification. Every
displayed edge condition below inherits `atr_regime=high`.

## Authority correction

The original registry omitted the common discovery base predicate
`atr_regime=high`. The Phase-2B freeze audit found the omission before event
counts or PnL were inspected. All source candidates for all nine edges contain
it; restoring it is an `AUTHORITY_REPAIR`, not a result-driven modification.
Every displayed edge-specific condition below inherits `atr_regime=high`.

## Common fields

All nine records inherit:

- execution contract: `STRATEGY_EXECUTION_BASELINE_G1_V1`;
- overlap policy: `STRATEGY_OVERLAP_BASELINE_G1_V1`;
- direction lineage: historical `TripleBarrierOutcomeGenerator` short
  `trade_direction=-1` (distinct from breakout event direction `+1`);
- decision/entry: after completed condition bar / next source-bar open;
- exit: short 1-ATR TP, short 1-ATR SL, or tenth-bar close;
- repeated signals: first event only while pending/active;
- position unit: one normalized short unit;
- gross return: signed entry-to-exit price change before costs;
- required costs: spread, commission, slippage, and applicable financing;
- research-property continuity: same exact predicate, economic direction,
  ATR scale, and 10-source-bar horizon, with the necessary next-open shift;
- forbidden adaptations: all items frozen in the common execution contract;
- evidence status: `GENERATION_1_DERIVED_STRATEGY_HYPOTHESIS`,
  `NOT_PROSPECTIVE_CONFIRMED`, `NOT_STRATEGY_VALIDATED`.

## Edge-specific records

| Hypothesis | Source authority | Support | Condition / observability | Specific execution risk |
|---|---|---:|---|---|
| STRAT_G1_0001_V1 | EDGE_G1_0001, CLUSTER_0001, source set `sha256:f52dc1efd7dd9841161fcba57639043fdcc0352ef0883da0a809bdc427e148c9` | 13 | Q3 breakout AND high prior-state Parkinson regime AND above PDL; `REQUIRES_PRIOR_STATE` | Three nested filters and annual volatility-state lineage may concentrate events |
| STRAT_G1_0013_V1 | EDGE_G1_0013, CLUSTER_0013, source set `sha256:546c30b02c1d38fdebd3b10b193840dee19b8248ccd346c209eda0786f2aa3b6` | 9 | below PDH AND above PDL AND normal prior-state range regime; `REQUIRES_PRIOR_STATE` | UTC previous-day levels and annual range-state boundaries must reproduce exactly |
| STRAT_G1_0002_V1 | EDGE_G1_0002, CLUSTER_0002, source set `sha256:214c040140d65d7f153831759a5ad72f23a3b6e2be7c361b6d6ac58d40060e35` | 10 | high prior-state Parkinson regime AND below PDH AND Wednesday; `REQUIRES_PRIOR_STATE` | UTC weekday/day-level alignment and volatility state are coupled |
| STRAT_G1_0016_V1 | EDGE_G1_0016, CLUSTER_0016, source set `sha256:261e02fd8c81d8129c07c0fa0dce5f02c903bd679a9c574923a4c66913595514` | 33 | below PDH AND London; `REQUIRES_PRIOR_STATE` | UTC session boundary, prior-day level, and next-open spread must be explicit |
| STRAT_G1_0019_V1 | EDGE_G1_0019, CLUSTER_0019, source set `sha256:024dc0694767e0fc5629b64ebdb953a40f50ebad6827362973327918063fa151` | 53 | Wednesday; `SAFE_AT_DECISION_TIME` | Broad root predicate creates many overlapping breakout events |
| STRAT_G1_0024_V1 | EDGE_G1_0024, CLUSTER_0024, source set `sha256:8b93871a30fb0d1c376e58bb2839baf6a03fc68376bbb74e88daa775d6079754` | 8 | London AND Thursday; `SAFE_AT_DECISION_TIME` | Session/timezone mapping and intraday spread profile are material |
| STRAT_G1_0027_V1 | EDGE_G1_0027, CLUSTER_0027, source set `sha256:c5f231fb7c1215feca1e0d49caacf7e0b1bc8f08e654a3d5848f15e9e46a3570` | 13 | Q2 breakout AND above PDL; `REQUIRES_PRIOR_STATE` | ATR appears in condition, location, barriers, and sizing scale |
| STRAT_G1_0023_V1 | EDGE_G1_0023, CLUSTER_0023, source set `sha256:23c3b05004d6d03b513a882646a025589a28fb12850f22a92ac63cf996c27a3d` | 17 | Q2 breakout AND high prior-state Parkinson regime; `REQUIRES_PRIOR_STATE` | Quantile-state reproducibility and rolling warm-up can alter eligibility |
| STRAT_G1_0022_V1 | EDGE_G1_0022, CLUSTER_0022, source set `sha256:a03c400603db5653a0b4396159032c9585ecebe8378a5e3ec0694bcdac5cbdc6` | 120 | Q3 breakout; `REQUIRES_PRIOR_STATE` | Broad root predicate creates overlap and high turnover |

“Support” is the number of significant S04 raw candidates containing the
representative pattern. It is lineage context, not a trade count.
