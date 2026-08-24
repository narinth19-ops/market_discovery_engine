# Phase 3B-R2 Execution Authorization

Status: `AUTHORIZED — NOT EXECUTED`

## Purpose

This authorization permits exactly one atomic Phase 3B robustness execution
using the reproducible Phase 3B-R2 authority boundary.

This document does not execute the run.

## Historical R1 State

R1 remains preserved as:

- Status: `BLOCKED AT OUTCOME MATERIALIZATION`
- Execution attempt:
  `sha256:9fdbe758cc4add24a837fb66043a1c8a6dd50736f16bc8534e47491b24494783`

R1 produced:

- validated edges completed: 0/9
- result identity: none
- outcome artifacts: 0

No R1 result-bearing artifact is reused.

## R2 Repository Authority

Repository authority:

`f734b94300ac911aaa599ceed0c70c32619f8c58`

Launcher identity:

`sha256:ce0afe8984466eb1100d372c6ab8621d91f7f9d8cb6f871dfe0c29be22befcbe`

Frozen runner identity:

`sha256:48149c7be7306af512db95f742c76b5584bf0354c05ddf0989d28ee52eb78952`

## Scientific Authorities

Unchanged:

- Run manifest:
  `sha256:f161be6f15c3f93c1f39d08482265e1abedc98a806f3beda048091e8f0d85be7`

- Protocol:
  `sha256:4f3222f3f3b0cd4dc50082d47f1ff2b49eaf0db020196612ff5047615ae2834f`

- Cost grid:
  `sha256:88c6fb943a11f8c2b0565b99f74c26a8ed2a6140cc8b88452b4d9f7c39a2425c`

- Metrics:
  `sha256:a7e35be2bdfdb8992489819de72bf4942274676722eef2a9f419dc4634d871b2`

- Segmentation:
  `sha256:e4fb074fe65a9d5bd7c52de3e736ae8850e73215e1a260f83b1a773d6763e908`

- Classification:
  `sha256:9d050595683df1b6de980c193c40408d931f9013041067f1ee4abd61972fb5cd`

## Authority Change

The previous R1 preimage construction could not be recovered from tracked
or historical repository evidence.

A new reproducible authority boundary is introduced:

- invocation authority version: 2
- execution attempt version: 2

The new authority requires explicit canonical preimages and deterministic
identity recomputation.

## Execution Gate

Exactly one execution is authorized.

Required conditions:

- authority identity verification passes;
- runner identity verification passes;
- result carrier write authority passes;
- execution remains atomic;
- no intermediate result inspection occurs.

## Prohibited Actions

Before atomic completion:

- no outcome artifact inspection;
- no classification inspection;
- no optimization;
- no parameter changes;
- no strategy modification;
- no future confirmation access.

