# Edge-to-strategy mapping

All conditions are exact conjunctions. `t` denotes the completed one-minute
breakout source bar. Every hypothesis uses the common short/next-open/1-ATR/
10-bar contract; differences are limited to the frozen condition.

> **Pre-execution authority repair:** Phase 1 omitted the inherited predicate
> `atr_regime=high`. Phase 2B's freeze audit detected this before event counts
> or PnL. Every source candidate contains it, so each displayed edge condition
> is `atr_regime=high AND <condition>`; identity carriers bind the full tuple.

> **Pre-execution authority repair:** the original Phase-1 translation omitted
> the inherited discovery-universe predicate `atr_regime=high`. Phase 2B's
> freeze audit detected this before event counts or PnL were inspected. Every
> authoritative source candidate contains that predicate, so each displayed
> edge condition below is now interpreted as `atr_regime=high AND <condition>`.
> The identity carrier records the complete sorted predicate tuple.

## Predicate semantics

| Predicate | Historical definition | Observability |
|---|---|---|
| `breakout_strength_bucket=Q2` | `(close_t-high_{t-1})/ATR14_t` in `(.25,.50]` | `REQUIRES_PRIOR_STATE`; known after close `t` |
| `breakout_strength_bucket=Q3` | same quantity in `(.50,1.00]` | `REQUIRES_PRIOR_STATE`; known after close `t` |
| `parkinson_volatility_regime=high` | 20-bar Parkinson volatility above the prior-training upper tertile | `REQUIRES_PRIOR_STATE`; known after close `t` |
| `pdh_distance_bucket=below` | `(close_t-previous UTC-day high)/ATR14_t <= -.5` | `REQUIRES_PRIOR_STATE`; known after close `t` |
| `pdl_distance_bucket=above` | `(close_t-previous UTC-day low)/ATR14_t > .5` | `REQUIRES_PRIOR_STATE`; known after close `t` |
| `range_compression_regime=normal` | current range/20-bar mean range in the prior-training middle tertile | `REQUIRES_PRIOR_STATE`; known after close `t` |
| `session=London` | historical UTC hour in `[08:00,13:00)` | `SAFE_AT_DECISION_TIME` |
| `weekday=Wednesday/Thursday` | UTC timestamp day name | `SAFE_AT_DECISION_TIME` |

Prior-training tertile boundaries are fitted only from earlier annual
observations in the historical walk-forward path. Phase 2 must reproduce and
freeze that state path; it may not refit boundaries using the evaluation year.

## Nine mappings

| Strategy hypothesis | Source edge | Exact canonical condition | Source-set identity | Observability | Decision gate |
|---|---|---|---|---|---|
| STRAT_G1_0001_V1 | EDGE_G1_0001 / CLUSTER_0001 | `breakout_strength_bucket=Q3 AND parkinson_volatility_regime=high AND pdl_distance_bucket=above` | `sha256:f52dc1efd7dd9841161fcba57639043fdcc0352ef0883da0a809bdc427e148c9` | `REQUIRES_PRIOR_STATE` | READY_FOR_FIXED_STRATEGY_BACKTEST |
| STRAT_G1_0013_V1 | EDGE_G1_0013 / CLUSTER_0013 | `pdh_distance_bucket=below AND pdl_distance_bucket=above AND range_compression_regime=normal` | `sha256:546c30b02c1d38fdebd3b10b193840dee19b8248ccd346c209eda0786f2aa3b6` | `REQUIRES_PRIOR_STATE` | READY_FOR_FIXED_STRATEGY_BACKTEST |
| STRAT_G1_0002_V1 | EDGE_G1_0002 / CLUSTER_0002 | `parkinson_volatility_regime=high AND pdh_distance_bucket=below AND weekday=Wednesday` | `sha256:214c040140d65d7f153831759a5ad72f23a3b6e2be7c361b6d6ac58d40060e35` | `REQUIRES_PRIOR_STATE` | READY_FOR_FIXED_STRATEGY_BACKTEST |
| STRAT_G1_0016_V1 | EDGE_G1_0016 / CLUSTER_0016 | `pdh_distance_bucket=below AND session=London` | `sha256:261e02fd8c81d8129c07c0fa0dce5f02c903bd679a9c574923a4c66913595514` | `REQUIRES_PRIOR_STATE` | READY_FOR_FIXED_STRATEGY_BACKTEST |
| STRAT_G1_0019_V1 | EDGE_G1_0019 / CLUSTER_0019 | `weekday=Wednesday` | `sha256:024dc0694767e0fc5629b64ebdb953a40f50ebad6827362973327918063fa151` | `SAFE_AT_DECISION_TIME` | READY_FOR_FIXED_STRATEGY_BACKTEST |
| STRAT_G1_0024_V1 | EDGE_G1_0024 / CLUSTER_0024 | `session=London AND weekday=Thursday` | `sha256:8b93871a30fb0d1c376e58bb2839baf6a03fc68376bbb74e88daa775d6079754` | `SAFE_AT_DECISION_TIME` | READY_FOR_FIXED_STRATEGY_BACKTEST |
| STRAT_G1_0027_V1 | EDGE_G1_0027 / CLUSTER_0027 | `breakout_strength_bucket=Q2 AND pdl_distance_bucket=above` | `sha256:c5f231fb7c1215feca1e0d49caacf7e0b1bc8f08e654a3d5848f15e9e46a3570` | `REQUIRES_PRIOR_STATE` | READY_FOR_FIXED_STRATEGY_BACKTEST |
| STRAT_G1_0023_V1 | EDGE_G1_0023 / CLUSTER_0023 | `breakout_strength_bucket=Q2 AND parkinson_volatility_regime=high` | `sha256:23c3b05004d6d03b513a882646a025589a28fb12850f22a92ac63cf996c27a3d` | `REQUIRES_PRIOR_STATE` | READY_FOR_FIXED_STRATEGY_BACKTEST |
| STRAT_G1_0022_V1 | EDGE_G1_0022 / CLUSTER_0022 | `breakout_strength_bucket=Q3` | `sha256:a03c400603db5653a0b4396159032c9585ecebe8378a5e3ec0694bcdac5cbdc6` | `REQUIRES_PRIOR_STATE` | READY_FOR_FIXED_STRATEGY_BACKTEST |

Readiness means semantics are sufficiently specified to build a fixed
historical validation harness. It is unrelated to expected profitability.
