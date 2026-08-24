# Dependency and reproducibility contract

## Frozen dependency candidate

```text
distribution: python-flint
version: 0.9.0
source: PyPI release files only
source commit: 572c8a213a88c0f92feb1bdb938ce4622f4517fa
Python: CPython 3.12.x
```

The next milestone must add a committed project dependency mechanism before
installing the evaluator dependency. It must use exact versions and hashes and
must prohibit an unpinned source build.

Initial authoritative wheel inventory:

| platform | wheel | SHA-256 |
|---|---|---|
| macOS 11+ arm64, CPython 3.10+ ABI | `python_flint-0.9.0-cp310-abi3-macosx_11_0_arm64.whl` | `025fd4e77f2cbbf40f63b9cd7571aad3803deb57aecd72e7c397480fe84921a0` |
| manylinux glibc 2.17+ x86-64, CPython 3.10+ ABI | `python_flint-0.9.0-cp310-abi3-manylinux2014_x86_64.manylinux_2_17_x86_64.whl` | `376b88cacd30612479e839ffdba887599d3f9c8c0e214852bf80bb2b194e4d76` |
| manylinux glibc 2.27+/2.28+ arm64, CPython 3.10+ ABI | `python_flint-0.9.0-cp310-abi3-manylinux_2_27_aarch64.manylinux_2_28_aarch64.whl` | `0e681705564a22367def0e026185af43783fd466839493baf7bc21c9e506bf15` |

Only platforms represented in the committed hash inventory may execute the
authoritative evaluator. Additional platforms require an explicit reviewed
wheel hash or a separately frozen native build toolchain.

## Runtime authority checks

Startup must verify and bind into evaluator metadata:

- `python-flint` distribution version;
- exposed FLINT/native version information;
- evaluator algorithm version;
- working precision in bits;
- integration tolerance and resource limits;
- endpoint-split policy version.

If the wheel does not expose enough native identity to distinguish its bundled
FLINT build, the wheel SHA-256 is the native implementation authority and must
be included in the environment/implementation manifest. A package-version
string alone is insufficient.

The backend's own installation self-test must run in dependency CI, followed
by repository certification tests on macOS arm64 and Linux x86-64. Linux arm64
is supported by a published wheel but is not an initial required CI executor.

## Precision and determinism

The algorithm uses a frozen starting precision and doubles precision according
to a deterministic schedule until the requested enclosure width is met or a
frozen maximum is reached. Thread count is fixed to one for authoritative
generation. Adaptive integration limits and subdivision policy are frozen as
algorithm metadata.

Determinism means identical authoritative interval bytes under the frozen
implementation artifact and platform contract. Mathematical interval overlap
across separately approved platforms is also required; byte equality across
different native wheels is not assumed until demonstrated and frozen by D07.

## Failure behavior

Import failure, version/hash mismatch, non-finite balls, failed analyticity
checks, resource exhaustion or excessive interval width must produce a closed
failure. SciPy may exist only in a separately labelled development cross-check
and must never be imported as an authoritative fallback.

## D07 facts to bind later

D07 must eventually bind the backend/wheel identity, algorithm version,
precision schedule, endpoint policy, interval endpoint representation and
canonical serialization. Phase 0.2A does not freeze a project-wide numeric
encoding or claim cross-platform byte identity.
