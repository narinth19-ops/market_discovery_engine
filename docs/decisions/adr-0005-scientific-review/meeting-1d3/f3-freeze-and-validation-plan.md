# F3 Freeze and Validation Plan

## Freeze timing

| time | required frozen facts |
|---|---|
| T0 ADR-0005 acceptance | scientific F3 model, invariants, eight-dimension authority, null/invalid distinction, revision dependencies |
| T1 statistical contract freeze | D03a/D03b linkage, support/missingness consumers, numeric/category contract, validation references |
| T2 future-data eligibility lock | initialization source/cutoff, source version, custody, feature-state authority, revision policy |
| T3 confirmation run creation | exact algorithm/initialization/transition/run identities and shared starting state |
| T4 observation processing | prior state, source observation identity, predicate vector and transition evidence |
| T5 family sealing | complete ordered evidence, final state lineage, failure/revision ledger and no-peeking attestation |

No scientifically material parameter may first become discretionary after T2,
and no result-bearing information may alter any earlier freeze.

## Validation specification

Before D03a approval, outcome-independent validation must cover:

- historical F1/F2 replay against frozen inputs/state;
- prospective causality and self-influence vectors;
- exact boundary equality and category vocabulary;
- every initialization alternative considered;
- deterministic state-transition sequences;
- UTC session boundaries, midnight and weekday vectors;
- warm-up, missing prior state, NaN and non-finite vectors;
- missing/unknown/invalid classification separation;
- revision substitution and sealed-state rejection;
- shared-state equality across all candidates;
- candidate-specific mutation rejection;
- deterministic replay and cross-platform binary64 review.

Validation plan state: **READY_FOR_FORMAL REVIEW**, but executable tests are not
authorized.
