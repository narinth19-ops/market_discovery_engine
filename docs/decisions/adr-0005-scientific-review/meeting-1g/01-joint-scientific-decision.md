# Meeting 1G — Joint scientific decision

Status: **D02/D03b/D04/D05/D06 SELECTED — FORMAL APPROVAL PENDING**

## Primary scientific claim

For frozen candidate `c`, future observations satisfying its frozen selection
semantics continue, over the supported-month population, to exhibit a positive
average ten-source-bar simple close-to-close return in the candidate's frozen
Generation 1 reference direction.

This is a claim about persistence of a conditional mathematical market
property. It is not a trading rule, profitability claim, cost-adjusted return,
portfolio return, Sharpe claim, causal claim, or production-readiness claim.

## Joint decision

- **D03b:** unscaled simple close-to-close return from the candidate observation
  row close to the close of the tenth subsequent canonical source bar.
- **D04:** immutable preregistered Generation 1 `reference_direction`, with
  `d_c in {-1,+1}`, bound as candidate metadata before future-data exposure.
- **D05:** arithmetic mean of finite direction-aligned observation returns in a
  supported calendar month.
- **D06:** equal weighting of supported calendar months.
- **D02:** expected value of that equal-month monthly mean population.

Ten bars retain the only concrete historically grounded main-pipeline outcome
time scale while separating the scientific market-return target from the
strategy-like ATR barrier payoff. The horizon is now prospective scientific
authority; it is not inherited from a code default. Source-bar identity and
custody remain separately frozen future-input facts.

## Direction authority

Direction is selected because the preregistered Generation 1 procedure defined
the reference direction, not because of the realized count or magnitude of
directions. Future re-estimation, reversal or replacement is prohibited. An
absent, non-binary, mismatched or unverifiable direction is `INVALID` and fails
before outcome aggregation.

Direction occurs exactly once in `z_(c,i)=d_c*y_(c,i)`.

## Outcome integrity

- Exact zero return is valid evidence.
- NaN, infinity, non-positive price, malformed timestamp, duplicate observation
  identity, or unverifiable ordering is `INVALID`.
- A legitimately absent tenth-bar endpoint is `UNAVAILABLE`, never zero.
- Overlapping horizons are permitted and recorded; later inference must address
  their dependence.
- Out-of-order ingestion cannot silently mutate evidence; an authorized replay
  is governed by the revision contract.
- Transaction costs are excluded because the target is a market property, not
  an executable-strategy return.
