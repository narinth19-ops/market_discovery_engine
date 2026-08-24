# D37 Phase 0.2B-2 — certified reference-law GREEN result

Status: **COMPLETE**

## Mathematical implementation

The production module implements the universal Brownian reference survival law

```text
S_Q(x) = (1/pi) * integral_0^(pi/2)
         sqrt((x/sin(theta)) / sinh(x/sin(theta))) dtheta,
         x > 0.
```

It returns exact `[0.5,0.5]` at zero and uses the exact enclosure transform
`[1-U,1-L]` for negative statistics. It never performs a negative-side
integral.

The authoritative backend is the gated `python-flint==0.9.0` wheel with
bundled FLINT 3.6.0. There is no ordinary floating-point integration or
fallback numerical path.

## Certification architecture

For positive `x`, the deterministic endpoint is

```text
delta = min(1/100, exact_binary_float(x)/64).
```

The omitted endpoint is enclosed by monotonicity:

```text
0 <= I_endpoint <= delta * f_x(delta).
```

The proper interval `[delta,pi/2]` is evaluated with `acb.integral`. Its
callback uses ACB operations and, when analytic certification is requested,
rejects balls that cannot exclude a zero of `sin`, a zero of `sinh`, or a
nonpositive real part at the selected square-root branch. An indeterminate,
non-finite or materially non-real integration result fails closed.

The endpoint and proper-integral balls are added before division by the Arb
ball for `pi`. Arb therefore encloses transcendental, integration and rounding
error through the complete authoritative calculation.

## Precision and exposed bounds

`PrecisionPolicy(initial_bits,growth_factor,maximum_bits)` is explicit and
immutable. Evaluation follows that finite deterministic schedule until the
exposed probability interval meets the caller's absolute tolerance. Maximum-
precision exhaustion raises `ReferenceLawCertificationError`.

Arb balls are converted to exact Python `Decimal` interval endpoints by
parsing the midpoint-radius enclosure emitted by Arb and subtracting/adding
the printed radius under directed decimal rounding. Probability bounds are
then intersected with the mathematical range `[0,1]`. No midpoint or inward-
rounded binary float is presented as a certified probability bound.

This freezes the in-process scientific carrier behavior only. D07 still owns
canonical serialized bytes and cross-platform artifact identity.

## Certified critical values

With probability tolerance `1e-8` and policy `(128,2,1024)`, certified
monotone inversion returned:

| upper-tail level | critical-value interval | certified lower-end tail | certified upper-end tail |
|---:|---:|---:|---:|
| `0.05` | `[5.32267963886261, 5.322680175304413]` | `0.050000006326714352495878856994816292467061932785008655190936` | `0.049999993356391943952562118574959482553014903301054378306379` |
| `0.01` | `[8.613186836242676, 8.613188982009888]` | `0.010000002019513615165077479829133111803450181009276748067584` | `0.0099999914458685674441042569548969754928474301018981428484639` |
| `0.005` | `[10.017265319824219, 10.017269611358643]` | `0.0050000043116386520472051405690367801177996227299370076136460` | `0.0049999937018473840776639454517341271889761054110647158681865` |
| `0.001` | `[13.264154434204102, 13.264171600341797]` | `0.0010000066343211517694142855806391416692508534952902329842369` | `0.00099999810890076046862215960475352189240600420290758091131136` |
| `0.05/374` | `[17.309921264648438, 17.31005859375]` | `0.00013369216206084622693431693577852303904036742689840596877855` | `0.00013368302042890847381134441879941687790605057449240039449031` |

The smallest Holm critical bracket has a probability crossing band of about
`9.142e-9`, below its requested `1e-8` inversion tolerance. A direct certified
tail evaluation at `x=17` had interval width `1.336e-37`, also below the frozen
`1e-8` D37 requirement.

## Development cross-check

The certified calculations were compared at `x=0.5,1,2,4,8,16,18` with the
previous non-authoritative development values. Every certified result lies in
the previously frozen coarse independent range. The displayed development
floats are rounded point estimates and fall outside the much narrower balls by
only `8.3e-21` to `1.8e-17`; they are numerically compatible at their stated
precision. Certified bounds were not widened or moved to contain them.

## Performance

Observed on the active macOS arm64 CPython 3.12.4 environment:

- one central positive evaluation: approximately `0.026` seconds;
- one `x=16` to `18` evaluation: approximately `0.034` seconds;
- five required critical-value inversions: approximately `4.12` seconds total.

Correctness and enclosure authority remain prior to optimization.

## Validation

```text
focused reference-law suite: 64 passed
backend/D37-focused suite: 113 passed
broader statistics suite: 250 passed, 1 existing unrelated precision warning
```

## Gates unchanged

- scientific D37 protocol changed: no;
- D37 calibration executed: no;
- future confirmation outcomes accessed: no;
- D09/D11 remain `SCIENTIFICALLY_SELECTED_PENDING_D37`;
- confirmation implementation gate remains closed.

Recommended next milestone:

```text
D37 LEVEL 1 — FROZEN 10-DESIGN SENTINEL DIAGNOSTIC CALIBRATION
```

That diagnostic requires a separate explicit execution milestone.
