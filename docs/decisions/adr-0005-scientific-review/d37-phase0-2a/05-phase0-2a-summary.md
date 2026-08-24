# D37 Phase 0.2A summary

Status: **COMPLETE — VALIDATED DEPENDENCY ARCHITECTURE SELECTED**

Decision: `SELECT_VALIDATED_DEPENDENCY`

The selected backend is `python-flint==0.9.0` with bundled FLINT/Arb ball
arithmetic. The authoritative evaluator will use the exact Craig–Laplace
integral, an analytic monotone endpoint bound, and Arb's rigorous proper-
integral enclosure. There is no SciPy fallback.

The repository currently has no committed dependency manifest, lockfile or CI
workflow. Phase 0.2B must therefore begin with a separate reproducible-
dependency commit before adding RED evaluator contracts. The evaluator remains
unimplemented and D37 Phase 0.2 remains blocked.

## RED contract for Phase 0.2B

The RED suite must specify:

1. exact `p(0)=0.5`;
2. immutable interval invariants and bounds in `[0,1]`;
3. symmetry and interval-safe monotonicity;
4. endpoint-split certification at small positive `x`;
5. central and extreme-tail evaluations;
6. width no greater than `1e-8` at all required Holm levels;
7. certified critical-value intervals for `0.05`, `0.01`, `0.005`, `0.001`
   and `0.05/374`;
8. compatible overlapping or nested results under precision refinement;
9. deterministic replay and canonical carrier identity;
10. rejection of NaN, unsupported infinities, precision and tolerance errors;
11. backend version/hash mismatch rejection;
12. fail-closed behavior when the backend is absent or certification fails;
13. a source-level or injected-boundary test proving no silent SciPy fallback;
14. mutation rejection for any derived offline reference artifact.

## Gates unchanged

- D37 scientific method: unchanged.
- D37 certification width: unchanged.
- Future confirmation outcomes accessed: no.
- D37 calibration executed: no.
- D09/D11: `SCIENTIFICALLY_SELECTED_PENDING_D37`.
- Confirmation implementation gate: closed.

Recommended next milestone:

```text
D37 PHASE 0.2B-0 — REPRODUCIBLE PYTHON-FLINT DEPENDENCY AND BACKEND IDENTITY GATE
```

Only after that gate is green should Phase 0.2B create the evaluator RED tests
and implement the certified Craig–Laplace integration and inversion boundary.
