# Overlap and repeated-signal policy

Policy ID: `STRATEGY_OVERLAP_BASELINE_G1_V1`

## Per-hypothesis baseline

- **Repeated signal while flat:** accept the event and open one unit at the
  next-bar open.
- **Repeated signal while pending entry:** ignore it; the first event owns the
  pending order.
- **Repeated signal while holding:** ignore it; do not reset barriers, extend
  the timeout, pyramid, or create an overlapping lot.
- **After exit:** the next condition first observed on a later completed bar
  may create a new trade.

This one-active-trade-per-hypothesis policy avoids converting overlapping
10-bar observations into leverage and gives every accepted trade a unique
event owner. Ignored event counts must be reported separately.

## Between hypotheses

Phase 2 evaluates each hypothesis independently. Simultaneous signals across
hypotheses therefore remain separate experiment records and are not combined
into a portfolio, netted, ranked, or capital-constrained against one another.
Conflicting economic directions cannot arise in V1 because all nine inherit
short direction; if a future contract introduces conflict, this policy must be
amended before results are viewed.

## Known dependence

The hypotheses share breakout event ancestry and several nested predicates:

- EDGE_G1_0022 (`Q3`) overlaps EDGE_G1_0001 (`Q3` plus volatility/location);
- EDGE_G1_0023 and EDGE_G1_0027 both condition on `Q2` breakout strength;
- EDGE_G1_0019 (`Wednesday`) overlaps EDGE_G1_0002;
- EDGE_G1_0016 and EDGE_G1_0024 share London-session exposure;
- PDH/PDL, volatility, and range-state predicates derive from common prices.

Phase 2 must report simultaneous-event and exposure-overlap counts and must not
interpret the nine results as independent trials. Portfolio interaction is a
later milestone.
