# Historical Outcome Semantics

## Generic carrier

`ForwardOutcome.value` intentionally admits forward return, R-multiple,
excursion, or another future metric. Its constructor requires only a positive
horizon; it does not require finiteness, bounds, generator identity, direction
alignment, price-source identity, or transaction-cost semantics.

## Forward-return implementation

- start: event row;
- end: row `horizon` positions later;
- price: close at start and end;
- value: simple unaligned price return;
- direction: `SignalEvent.direction` is not applied;
- unavailable endpoint/event: no outcome emitted;
- scaling/cost: no additional scaling or cost;
- numeric form: Python/pandas binary float converted to `float`.

These are **HISTORICALLY_PROVEN** implementation facts, not an accepted
confirmation contract.

## Triple-barrier implementation

- entry: event-row close;
- scale: event-row ATR;
- barriers: configured TP/SL ATR multiples;
- direction: generator-owned `trade_direction`, separate from event direction;
- horizon: configured maximum holding in rows/bars;
- output: `1` for TP, `-1` for SL, `-1` when both hit in one bar, `0` on timeout
  or when the available path ends without a hit;
- invalid/missing/non-positive ATR: no outcome emitted;
- costs: none;
- metadata: entry, ATR, barriers, reason, bars held, direction, and multiples.

These are **HISTORICALLY_PROVEN** implementation facts. The described main
pipeline parameterization is **RECONSTRUCTABLE_BUT_NOT_FROZEN** because project
specification explicitly denies it constitutional authority.

## Validation consumption

Historical candidate validation treated selected `outcome_value` as the
numeric statistical input. One extractor explicitly drops nulls. Other
streaming/cache paths iterate values without an explicit common finite-value
contract. Outcomes can overlap because generation is per event and no
observation-level de-overlap rule was found in the reviewed path.

## Classification summary

- historical existence of multiple outcome meanings: HISTORICALLY_PROVEN;
- one canonical historical meaning for all frozen candidates: SCIENTIFIC_DECISION_REQUIRED;
- exact generator-to-family provenance: RECONSTRUCTABLE_BUT_NOT_FROZEN / incomplete;
- using historical performance to choose among meanings: EXPLORATORY_ONLY and prohibited;
- confirmation outcome transformation: SCIENTIFIC_DECISION_REQUIRED.
