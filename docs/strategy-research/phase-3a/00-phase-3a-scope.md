# Phase 3A Scope and Authority Freeze

Status: `FROZEN — PHASE 3 EXECUTION NOT PERFORMED`

Phase 3A is a result-aware robustness specification. It is not independent
confirmation. It consumes the immutable Phase 2B ledgers and does not rerun
the market simulation.

## Input authority

- Phase 2B result: `sha256:c4f72c963e320bc6a5e4c0c910519d53af61667a315705fe19019ed700fb8ed0`
- Corrected Phase 2B run: `sha256:e5376b7e3890bf3663910f5344f0f632857f0ccbfce650ff9efa906b507d8abc`
- Primary robustness set: the eight Phase 2B S1 edges.
- Secondary diagnostic set: `STRAT_G1_0023_V1`.

No edge may be removed, promoted, or suppressed using intermediate Phase 3
results. The common analysis applies to all nine.

## Identity authority

- Cost grid: `sha256:88c6fb943a11f8c2b0565b99f74c26a8ed2a6140cc8b88452b4d9f7c39a2425c`
- Robustness metrics: `sha256:a7e35be2bdfdb8992489819de72bf4942274676722eef2a9f419dc4634d871b2`
- Segmentation: `sha256:e4fb074fe65a9d5bd7c52de3e736ae8850e73215e1a260f83b1a773d6763e908`
- Classification: `sha256:9d050595683df1b6de980c193c40408d931f9013041067f1ee4abd61972fb5cd`
- Phase 3 protocol: `sha256:4f3222f3f3b0cd4dc50082d47f1ff2b49eaf0db020196612ff5047615ae2834f`
- Result-free Phase 3 run manifest: `sha256:f161be6f15c3f93c1f39d08482265e1abedc98a806f3beda048091e8f0d85be7`

The normative canonical preimages and nine input-ledger identities are in
`phase-3a-contract-manifest.json`.

## Optimization firewall

Phase 3 cannot change TP, SL, timeout, entry, direction, predicates, regime or
calendar filters, collision/gap rules, cost-dependent behavior, edge
combination, or portfolio weights. Diagnostic segmentation and winner-removal
sensitivity never become strategy rules.
