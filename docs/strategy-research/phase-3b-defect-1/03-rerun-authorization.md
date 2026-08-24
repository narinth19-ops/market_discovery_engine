# Corrected Phase 3B Rerun Authorization

Decision: **CORRECTED PHASE-3 EXECUTION AUTHORIZED**

This decision authorizes one corrected atomic batch in the next milestone. It
does not execute that batch.

## Identity separation

The scientific run manifest is unchanged:

`sha256:f161be6f15c3f93c1f39d08482265e1abedc98a806f3beda048091e8f0d85be7`

The new execution-attempt identity is:

`sha256:9fdbe758cc4add24a837fb66043a1c8a6dd50736f16bc8534e47491b24494783`

Its canonical preimage binds:

- attempt version 1;
- the unchanged scientific run manifest;
- protocol `sha256:4f3222f3f3b0cd4dc50082d47f1ff2b49eaf0db020196612ff5047615ae2834f`;
- cost grid `sha256:88c6fb943a11f8c2b0565b99f74c26a8ed2a6140cc8b88452b4d9f7c39a2425c`;
- metrics `sha256:a7e35be2bdfdb8992489819de72bf4942274676722eef2a9f419dc4634d871b2`;
- segmentation `sha256:e4fb074fe65a9d5bd7c52de3e736ae8850e73215e1a260f83b1a773d6763e908`;
- classification `sha256:9d050595683df1b6de980c193c40408d931f9013041067f1ee4abd61972fb5cd`;
- corrected code-authority HEAD `a675fe37a2f013391bc86d4d999ef21e64270d85`;
- invocation authority `sha256:00d78d554f9672f59e89275d9ed7a51ce1a71d034642a95a9a810e4464e2efc2`.

## Gate evidence

- Blocked attempt produced zero outcomes: pass.
- Root cause is understood and regression-tested: pass.
- Clean-environment import and manifest probe: pass.
- Phase 3 focused tests: 8 passed.
- Strategy regression: 59 passed.
- Scientific protocol changed: no.
- Strategy semantics changed: no.
- Cost grid changed: no.
- Future confirmation data accessed: no.
- D37 modified or executed: no.

Execution must use the canonical command in the correction record and must
remain atomic. Any authority mismatch blocks the batch before ledger loading.
