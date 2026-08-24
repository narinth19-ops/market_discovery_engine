# Observation Outcome Component Matrix

| ID | Component | Historical behavior | Normative authority | May confirmation inherit? | New choice required? |
|---|---|---|---|---|---|
| O1 | underlying market quantity | Generic carrier; forward return and barrier payoff both exist | none selecting one | only after provenance and scientific approval | yes |
| O2 | observation start time | event timestamp/row; outcome timestamp must equal event timestamp | ADR-0001 governs covered UTC storage, not event eligibility | timestamp meaning can be inherited; eligibility remains D03a | partial |
| O3 | end time / outcome horizon | generator-specific configurable rows/bars | ADR-0004 defers horizon | not without explicit outcome-horizon authority | yes |
| O4 | price reference | close-to-close for forward return; entry close plus high/low path for barriers | none selecting source or adjustment convention | only if chosen contract binds sources | yes |
| O5 | direction transformation | forward return ignores event direction; barrier has separate `trade_direction` | ADR-0004 freezes direction intent but defers inventory/owner | not until D04 relationship is resolved | yes |
| O6 | normalization/scaling | raw simple return versus ATR-scaled barrier payoff | none | only with explicit semantic justification | yes |
| O7 | transaction costs | absent in reviewed generators | none | absence cannot silently become confirmation authority | yes |
| O8 | zero outcome | natural zero return possible; barrier zero means timeout/no hit | none unifying meanings | no generic inheritance | yes |
| O9 | unavailable/non-finite | missing endpoint/event or invalid ATR suppresses outcome; null dropping is path-dependent; finiteness not enforced by carrier | none | no | yes |
| O10 | overlap | per-event generation permits overlapping forward paths; no de-overlap rule found | none | historical fact can be recorded, scientific handling remains coupled to inference | yes |
| O11 | source price/timestamp | close/high/low and event timestamp in reviewed generators | ADR-0001 partially owns UTC storage | only after data/source identity and price convention are frozen | yes |
| O12 | numeric representation | Python/pandas binary float; no canonical precision or non-finite rule | D07 remains open | no deterministic identity claim yet | yes |

Historically resolved at implementation-behavior level: **4/12** (O2, O7,
O10, O12). Even those four are not all confirmation-ready: O7, O10, and O12
still require explicit scientific or identity decisions.

Confirmation-owned scientific choices: O1, O3–O10, the source/price portion of
O11, and the deterministic representation portion of O12.
