# D37 Phase 0.2B-0 — backend identity gate checkpoint

Status: **COMPLETE**

## Dependency authority

The authoritative validated-numerics dependency is installed only through:

```text
requirements-statistics-validated.txt
python-flint==0.9.0
pip install --require-hashes
```

The requirements file authorizes only the reviewed PyPI wheel SHA-256 hashes
for macOS arm64, Linux x86-64 and Linux arm64. No unrelated dependency was
added or upgraded.

The active CPython 3.12.4 environment selected and verified:

```text
wheel: python_flint-0.9.0-cp310-abi3-macosx_11_0_arm64.whl
SHA-256: 025fd4e77f2cbbf40f63b9cd7571aad3803deb57aecd72e7c397480fe84921a0
```

## Observed backend facts

```text
python-flint distribution: 0.9.0
python-flint module: 0.9.0
bundled FLINT: 3.6.0
Python contract: CPython 3.12
platform contract: macOS-arm64
capability contract: ADR0005_D37_ARB_V1
```

Observed capability probes:

- Arb real ball arithmetic: available;
- ACB complex ball arithmetic: available;
- enclosed `sqrt`, `sin`, `sinh` and `exp`: available;
- deterministic 128-bit working-precision context and restoration: passed;
- observable ball radius: passed;
- `acb.integral`: available and produced a finite ball;
- integration callback received the required analytic-certification flag;
- upstream `python -m flint.test --quiet`: 227 tests and 3,092 doctests passed.

The production boundary verifies exact package and native versions, supported
Python/platform contracts and every capability above. Missing, wrong-version,
incomplete or non-finite backends fail closed. There is no SciPy fallback.

## Tests

RED state:

```text
ModuleNotFoundError:
No module named 'src.research.statistics.validated_numerics_backend'
```

GREEN validation:

```text
focused backend: 10 passed
D37-focused including backend, statistic, primitives and manifest: 49 passed
broader statistics: 186 passed, 1 existing SciPy precision warning
```

## Commits

```text
ce515da build(statistics): pin validated numerics backend
f349d60 test(statistics): specify validated numerics backend gate
8728856 feat(statistics): add validated numerics backend gate
```

## Boundaries not changed

- no Brownian reference-law evaluator was implemented;
- no Craig–Laplace integration was implemented;
- no D37 simulation or calibration was executed;
- no candidate or future confirmation outcome was accessed;
- the frozen D37 scientific protocol and `1e-8` certification requirement are
  unchanged;
- D09/D11 remain `SCIENTIFICALLY_SELECTED_PENDING_D37`;
- the confirmation implementation gate remains closed.

## Remaining D07 responsibility

D07 still owns canonical interval endpoint representation, evaluator/result
serialization, reference artifact identity, and any cross-platform byte-level
replay requirement. Phase 0.2B-0 freezes backend facts and semantic capability,
not global numerical serialization. Supported platforms must later produce
mathematically compatible enclosures; raw backend bytes need not match.

## Next milestone

```text
D37 PHASE 0.2B-1 — CERTIFIED CRAIG-LAPLACE EVALUATOR RED TESTS
```

That milestone must stop after its RED state and may not begin D37 calibration.
