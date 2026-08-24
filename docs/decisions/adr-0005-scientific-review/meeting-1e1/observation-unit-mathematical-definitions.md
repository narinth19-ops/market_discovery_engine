# Observation-Unit Mathematical Definitions

For candidate `c` and an occurrence `i` already deemed eligible by D03a:

- `t_i`: canonical UTC occurrence time;
- `P_s(i)`: frozen start-price functional;
- `P_e(i,h)`: frozen end-price functional at outcome horizon `h`;
- `r_i^S(h) = (P_e(i,h)-P_s(i))/P_s(i)`: simple return;
- `r_i^L(h) = log(P_e(i,h)/P_s(i))`: log return, requiring positive prices;
- `d_c in {-1,+1}`: frozen D04 candidate direction when used;
- `s_i`: outcome-independent normalization state available causally at `t_i`;
- `y_ci`: canonical D03b value.

## M1 — unsigned fixed-horizon price return

```text
y_ci = Q(P_s(i), P_e(i,h)),  Q in {r^S, r^L}
```

One observation means the unsigned market move over the frozen outcome
horizon after the candidate condition occurred. A positive eventual `theta_c`
would mean the approved monthly functional of those unsigned moves is positive.

## M2 — direction-aligned fixed-horizon price return

```text
y_ci = d_c * Q(P_s(i), P_e(i,h)),  Q in {r^S, r^L}
```

One observation means the market move over `h`, aligned to the frozen candidate
direction. A positive eventual `theta_c` would mean the approved monthly
functional is positive in that direction.

## M3 — directional ATR barrier payoff

Let `A_i` be causally available ATR state, `u,l > 0` frozen multiples, and `H`
a frozen maximum bar holding. Define the directional upper/lower barriers from
`P_s(i)`, `A_i`, and `d_c`. Then:

```text
y_ci = +1  if the favorable barrier is first hit within H
       -1  if the adverse barrier is first hit within H
        0  if neither is hit by the approved timeout rule
```

The simultaneous-hit rule, incomplete-path rule, bar definition, and direction
owner are constitutive. A positive eventual `theta_c` would mean positive
average monthly barrier payoff, not positive raw return or profitability.

## M4 — normalized or relative return

```text
y_ci = T(Q(P_s(i), P_e(i,h)), s_i)
```

`T` may be a frozen scale, a causal past-only scale, or an explicitly frozen
benchmark-relative transform. One observation means movement in the chosen
normalized/relative unit. A positive eventual `theta_c` would refer to that
unit and cannot silently be described as positive raw return.

These equations are alternatives for adjudication, not defaults. Exact price,
horizon, direction, normalization, state, and failure facts remain open.
