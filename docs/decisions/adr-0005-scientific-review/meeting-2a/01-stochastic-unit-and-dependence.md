# Meeting 2A — Stochastic unit and dependence

Status: **STRUCTURE SELECTED; ACROSS-MONTH ENVELOPE OPEN**

For candidate `c`, the inferential observations are the equal-weight supported
calendar-month outcomes

```text
X_(c,m) = M_(c,m),  m in S_c.
```

Individual ten-bar outcomes are inputs to a monthly mean, not independent
candidate-level replicates.

## Dependence layers

1. **Within month:** arbitrary dependence is allowed among eligible
   observations. Ten-bar horizons may overlap and occurrences may cluster. D05
   reduces the month to one inferential unit; observation count does not create
   extra candidate-level degrees of freedom.
2. **Across months:** serial dependence must be allowed. Overlap across month
   boundaries, persistent market state and changing support make independence
   unjustified. The exact stationary/mixing, block or long-run-variance envelope
   is not yet scientifically frozen.
3. **Across candidates:** arbitrary dependence is allowed. Candidates may share
   observations and predicates. This affects joint p-value dependence, not the
   candidate's temporal sampling unit. Holm does not require candidate
   independence when each marginal p-value is valid.

## Pre-exposure assumption classification

| Assumption | Classification | Reason |
|---|---|---|
| monthly independence | NOT_JUSTIFIED | overlap and persistent state can cross months |
| identical monthly distributions | NOT_JUSTIFIED | support and market state may change |
| normal monthly means | NOT_JUSTIFIED | no finite-count normality authority |
| symmetry around `theta_c` | NOT_JUSTIFIED | return and conditional-month distributions may be skewed |
| strict stationarity | PLAUSIBLE_BUT_UNPROVEN | usable model possibility, not current authority |
| weak dependence / mixing | PLAUSIBLE_BUT_UNPROVEN | economically plausible but rate/envelope is unfrozen |
| exchangeability | NOT_JUSTIFIED | time ordering and serial dependence matter |
| finite variance | PLAUSIBLE_BUT_UNPROVEN | simple return is not contractually bounded above |

No assumption is promoted to confirmation authority merely because a software
method needs it.
