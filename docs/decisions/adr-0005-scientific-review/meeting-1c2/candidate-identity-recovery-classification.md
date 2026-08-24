# Candidate Identity Recovery Classification

Primary classification: **R6 — CONFIRMATION_MEMBER_IDENTITIES_NEVER_MATERIALIZED**

## Basis

1. ADR-0004 unambiguously identifies the scientific family through 374 raw
   canonical Generation 1 candidates.
2. The SHA-only confirmation carrier was introduced after ADR-0004.
3. Its member identities are caller-supplied; no member producer or preimage is
   defined.
4. The introducing tests use synthetic identities.
5. No production constructor call, populated artifact, export script, external
   artifact reference, Git-history mapping, deleted producer, or actual
   374-member SHA set was found.
6. Downstream architecture propagates only a set-level manifest identity and
   therefore does not prove member materialization.

On available authority, there are no “original confirmation member identities”
whose semantic mapping was subsequently lost. The architecture defines a type
that such identities could inhabit, but repository evidence shows no completed
materialization event.

## Why not the other states

- **R1/R2:** no tracked or historical exact bridge exists.
- **R3:** no specific external frozen artifact is normatively referenced or
  content-identified.
- **R4:** no proven member preimage or actual SHA set exists.
- **R5:** would require evidence that original member identities existed. None
  was found; an unknown external file remains only an unsupported possibility.

## Recovery counts

| measure | count |
|---|---:|
| historical family members | 374 |
| actual confirmation member SHAs recovered | 0 |
| exact bridges recovered | 0/374 |
| authoritative populated confirmation manifests | 0 |

## Scientific consequence

The identity-governance infrastructure is incomplete, but the scientific
family is not lost. ADR-0004 plus the content-identified S04 cohort establishes
374 unique canonical historical candidates without using the later SHA-only
carrier.

Creating explicit semantic identities from that frozen set could preserve the
same scientific family, provided it is an openly approved new authority event
before future-data exposure. It would not recover old member SHA meaning and
must not be described as such.

Eligible future confirmation outcomes were not accessed in this review.
