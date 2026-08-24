# Selected certification architecture

Decision: **SELECT_VALIDATED_DEPENDENCY**

## Backend

Use `python-flint==0.9.0`, backed by the FLINT/Arb implementation bundled in
the selected PyPI wheel. Arb supplies arbitrary-precision ball arithmetic and
enclosed transcendental operations. `acb.integral` supplies the validated
proper-integral enclosure.

The repository supplies only the domain-specific proof layer:

1. exact Craig–Laplace representation of the Brownian law;
2. analytic endpoint split and monotone endpoint remainder;
3. callback analyticity checks;
4. adaptive precision and integration limits;
5. immutable result and verification contracts;
6. conservative critical-value inversion using certified probability balls.

It must not implement a general interval arithmetic library.

## Continuous p-value decision

**A continuous authoritative p-value is required by the existing contract.**

D11 freezes `p=Pr(Q>=SN)` and requires a candidate p-value for every finite,
evaluable statistic. D37 tests a finite Holm threshold grid, but that validation
grid does not redefine the issued p-value as a threshold-only decision. Raw and
adjusted p-values also remain result-bearing information in the exposure
contract.

A finite offline critical table is therefore insufficient as the sole
authority. It remains feasible and desirable as a versioned derived artifact
for deterministic regression checks and fast Holm comparisons.

## Error allocation

For requested absolute width `w`, the evaluator assigns explicit budgets to:

- endpoint remainder;
- validated proper-integral ball radius;
- division by the enclosed value of `pi`;
- symmetry subtraction, when applicable;
- critical-value inversion bracket.

The returned interval is authoritative only when its final outward enclosure
has width no greater than the requested contract and, for D37 tails,

```text
width <= min(1e-8, 0.005*u).
```

Increasing precision follows a deterministic schedule. Failure to converge
within frozen resource limits fails closed.

## Prohibited behavior

- no SciPy or ordinary floating-point fallback;
- no Monte Carlo in the authoritative evaluator;
- no bare midpoint presented as authority;
- no acceptance of an unrecognized backend/native version;
- no heuristic agreement promoted to certification;
- no D37 calibration execution in Phase 0.2B.

## Critical-value inversion

Inversion uses monotonicity and certified tail intervals. A candidate lower
endpoint may advance only when its entire tail interval is above `u`; an upper
endpoint may retreat only when its entire tail interval is below `u`. Ambiguous
comparisons trigger evaluator refinement. The result is a critical-value
interval, never an unjustified scalar root.
