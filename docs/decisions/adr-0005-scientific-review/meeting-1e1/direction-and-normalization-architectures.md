# Direction and Normalization Architectures

## Direction

| Architecture | Interpretation and owner | Duplicate-authority risk | Identity consequence | `theta_c > 0` interpretation |
|---|---|---|---|---|
| DIR-A unsigned base | D03b owns market move; D04 remains separate | low, but claim may omit frozen direction | bind base quantity only | positive unsigned conditional move |
| DIR-B direction-aligned outcome | D03b composes base quantity with D04 fact | risk if D03b also invents direction | bind base contract and D04 authority identity | positive move in frozen candidate direction |
| DIR-C direction in estimand | D03b emits raw quantity; D02 applies D04 | risk of D02 duplicating transformation rules | bind raw outcome, D04, and D02 composition | direction-aligned population quantity |

ADR-0004 requires direction preservation but does not decide which architecture
owns composition. DIR-B and DIR-C require D04. Direction intrinsic to M3 cannot
be applied twice. No architecture is selected.

## Normalization

| Architecture | Mathematical role | State | Same raw return can differ over time? | Scientific consequence |
|---|---|---|---|---|
| NORM-0 | identity transform | none | no | retains raw-return unit |
| NORM-F | divide/map using a preregistered fixed scale | frozen state | no for same bound state | may change unit; can preserve ordering when positive linear |
| NORM-P | transform using causally past-only `s_i` | evolving state | yes | changes object to state-relative movement; depends on state authority including F3 where used |
| NORM-X | another complete preregistered transform | explicit | depends on definition | new scientific object unless continuity is proved |

Normalization is not merely representation when it changes magnitude,
ordering, sign, zero, or conditioning interpretation. D07 encodes the chosen
mathematical value; it does not choose `T`. Statistical convenience cannot
justify normalization.

## Transaction-cost boundary

ADR-0004 concerns confirmation of mathematical market properties, not a
deployable trading strategy. Reviewed historical generators contain no spread,
slippage, commission, or execution model. Accordingly, costs are not silently
constitutive of D03b. A cost-adjusted outcome would be a distinct trading-
realization target requiring separate scientific authority and should at most
be a clearly secondary analysis unless the claim boundary is formally changed.
No cost model is selected.
