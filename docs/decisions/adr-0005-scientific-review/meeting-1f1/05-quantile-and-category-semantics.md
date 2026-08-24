# Quantile and category semantics

## Selected scientific rule

For sorted finite values `x[0] <= ... <= x[n-1]`, use probabilities `p=1/3`
and `p=2/3`. For each `p`, set `h=(n-1)p`, `j=floor(h)`, and `g=h-j`; the
empirical quantile is `(1-g)x[j] + g*x[j+1]`, with the endpoint term collapsed
when `j=n-1`. Sorting is ascending by numeric value; duplicates remain distinct
eligible observations.

This formula, rather than a contemporary library default or version string, is
the authority. Exact numeric encoding, canonical serialization and arithmetic
reproduction policy are `DEFERRED_TO_D07`.

## Classification truth table

| Condition | Category/state |
|---|---|
| finite `v <= q_low` | low |
| finite `q_low < v <= q_high` | medium |
| finite `v > q_high` | high |
| `q_low == q_high` or boundaries not strictly ordered | UNAVAILABLE |
| legitimate missing raw value or unavailable prior state | UNAVAILABLE |
| non-finite value, malformed value or unverifiable state | INVALID |

Boundary equality is right-inclusive, preserving the established category
semantics. A feature exactly equal to `q_low` is low; exactly equal to
`q_high` is medium. The minimum fitting population beyond the necessary
strictly ordered-boundary condition remains an intrinsic open D03a parameter.
