# Outcome Horizon and Price-Reference Authority Options

## Historically evidenced horizons

| Horizon | Semantics | Status |
|---|---|---|
| configurable `h` rows after event | fixed-horizon forward return; start event row, end row `h` | HISTORICALLY_GROUNDED |
| configured maximum holding `H` rows | barrier path monitored from next row through `H` | HISTORICALLY_GROUNDED |
| ten-bar maximum holding described for the main pipeline | reconstruction of current configuration, not constitutional authority | HISTORICALLY_GROUNDED but NOT FROZEN |
| arbitrary clock-time interval | no narrow historical authority found | SCIENTIFICALLY_PLAUSIBLE_NEW_CONFIRMATION_CHOICE only with rationale |
| horizon selected from observed support/effect | outcome-dependent | NOT_SCIENTIFICALLY_JUSTIFIED |

For bar-count horizons, start/end lookup must define ordering, duplicate
timestamps, market closures, truncated paths, and whether bars are source bars
or reconstructed intervals. For clock-time horizons, it must define endpoint
selection across closures and absent exact timestamps. Overlap is permitted by
historical per-event generation but must be recorded for dependence analysis.

## Price-reference options

| Convention | Provenance | Required freeze |
|---|---|---|
| event close to future close | historical forward-return implementation | source `close`, event-row alignment, `h`, missing endpoint, duplicates |
| event close with future high/low path | historical barrier implementation | `close/high/low`, bar order, barriers, ambiguous hit, timeout |
| next observable tradable price to later price | no reviewed historical authority | exact alignment and scientific reason; this is a new target |
| open/close or benchmark-relative convention | no reviewed historical authority | complete formula and independent justification |

Scientific price reference selects what is measured. D19/D32 later bind the
actual XAUUSD source, provenance, revision state, and deterministic lookup.
One cannot substitute for the other.

Outcome horizon is part of D03b and remains distinct from D14 experiment
duration. No horizon is selected.
