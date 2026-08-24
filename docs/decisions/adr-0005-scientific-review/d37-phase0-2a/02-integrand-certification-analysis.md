# Integrand certification analysis

For `x > 0`, define

```text
f_x(theta) = sqrt(y / sinh(y)),
y = x / sin(theta),
theta in (0, pi/2].
```

Then

```text
Pr(Q >= x) = (1/pi) * integral_0^(pi/2) f_x(theta) dtheta.
```

This follows exactly from the Brownian-bridge KL product

```text
L_J(s) = sqrt(sqrt(2s) / sinh(sqrt(2s)))
```

and Craig's representation of the normal survival function. It is not a
finite-KL approximation and introduces no spectral truncation remainder.

## Real-domain properties

- `f_x(theta) > 0` on `(0, pi/2]`.
- It is smooth on the open interval because `sin(theta) > 0` and
  `sinh(x/sin(theta)) > 0` there.
- At the right endpoint,

  ```text
  f_x(pi/2) = sqrt(x / sinh(x)).
  ```

- If `g(y)=sqrt(y/sinh(y))`, then

  ```text
  d log(g) / dy = 1/(2y) - coth(y)/2 < 0
  ```

  because `y*coth(y) > 1` for `y>0`. Since `x/sin(theta)` decreases with
  `theta`, `f_x` is strictly increasing in `theta`.

## Apparent singularity at zero

As `theta -> 0+`, `sin(theta) ~ theta` and

```text
f_x(theta)
  ~ sqrt(2*x/theta) * exp(-x/(2*theta)).
```

The exponential dominates every inverse power. Consequently `f_x` tends to
zero faster than any power and has a smooth flat real extension with value
zero at the endpoint. The displayed quotient is numerically awkward but the
integral is not divergent.

## Certified endpoint split

Choose an exactly represented `delta` with `0 < delta < pi/2`. Monotonicity
gives the rigorous bound

```text
0 <= integral_0^delta f_x(theta) dtheta
   <= delta * f_x(delta).
```

All quantities on the upper bound are evaluated as Arb balls with outward
error propagation. `delta` is reduced until this endpoint contribution fits
its allocated error budget. No evaluation at `theta=0` is required.

The remaining proper integral on `[delta, pi/2]` is evaluated by Arb's
rigorous `acb.integral`. The callback must honor its `analytic` flag. It must
return a non-finite ball whenever the integration ball cannot certify all of:

1. `sin(theta)` excludes zero;
2. `y=x/sin(theta)` stays inside the declared analytic domain;
3. `sinh(y)` excludes zero;
4. the quotient and square-root branch remain analytic on that ball.

Failure to prove any condition causes refinement or a fail-closed result, not
a pointwise fallback.

## Negative and zero arguments

The exact value at zero is `0.5`. Symmetry gives

```text
Pr(Q >= -x) = 1 - Pr(Q >= x),  x > 0,
```

with interval endpoints reversed under subtraction. The implementation must
not integrate a negative-`x` form across a different branch.

## Remaining implementation proof obligation

Phase 0.2B must demonstrate that the analytic callback and endpoint budget
produce finite enclosures of width at most `1e-8` throughout the declared
finite input domain and required inversion brackets. This document selects the
proof architecture; it does not claim that benchmark has already passed.
