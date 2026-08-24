# D03a Normative Proposal

Status: **BLOCKED_BY_MULTIPLE_SCIENTIFIC_CHOICES**

The following is a constrained proposal, not an approved complete contract.

## Common normative core

For every eligible future observation `O` and frozen candidate `C`:

1. `O` is validated against the authoritative future-input and UTC timestamp
   contracts.
2. One candidate-independent feature authority computes the eight-dimensional
   canonical feature vector using only allowed point-in-time information and
   the common authoritative state.
3. Regime classification uses state available before `O`; any update using `O`
   occurs afterward if the selected model permits updates.
4. Fixed buckets use the frozen F1/F2 formulas and explicit boundary inclusion.
5. Session and weekday use canonical UTC and the provenance-bound historical
   calendar rules.
6. `C`'s complete canonical predicate set is evaluated conjunctively against
   the vector.
7. The result is `TRUE`, `FALSE`, `UNAVAILABLE`, or `INVALID`; unavailable and
   invalid are not false.
8. No outcome, support, rank, disposition or candidate-specific fitting may
   influence feature state or membership.
9. Algorithm, initialization, transition, source revision and state identities
   cannot change after their respective freeze without a new authority/run.

## Missing clause

The proposal cannot yet state whether regimes use R1 fixed recovered boundaries
or an R4 prospective prior-only transition, nor which INIT option applies.
That choice changes the selected observation population and is scientifically
material.

D03b remains entirely separate and blocked.
