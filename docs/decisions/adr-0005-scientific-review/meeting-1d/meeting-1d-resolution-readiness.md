# Meeting 1D Resolution Readiness

Meeting status: **COMPLETE — RECOMMENDATIONS PENDING GOVERNANCE**

ADR-0005 remains **PROPOSED — Scientific Decisions Outstanding**.

| decision/component | state after review | reason |
|---|---|---|
| remediation principle | RECOMMENDED_PENDING_GOVERNANCE | scientifically preserves exact frozen membership without false recovery |
| remediation model | M2 RECOMMENDED_PENDING_GOVERNANCE | additive layered authority is most provenance-honest |
| ADR-0004 family source | READY_FOR_NEXT_REVIEW | exact content-identified 374-name view established |
| ADR-0004 impact | CLARIFYING_ADDENDUM recommended | records source and R6 without changing membership |
| D03 decomposition | RECOMMENDED_PENDING_GOVERNANCE | selection and outcome require distinct authorities |
| D03a | BLOCKED_BY_PREDICATE_SEMANTICS | conforming implementations could select different rows |
| D03b | BLOCKED_BY_SCIENTIFIC_CHOICE | outcome definition remains open |
| D04 | IN_REVIEW; BLOCKED_BY_GOVERNANCE | historical provenance is full, operative confirmation authority unapproved |
| D26 family identity authority | READY_FOR_NEXT_REVIEW | exact historical set resolved; new materialization needs approval |
| semantic identity binding | RECOMMENDED_PENDING_GOVERNANCE | layered additive identity prevents mutation and false continuity |
| manifest-to-semantic mapping | replaced by prospective materialization question | no historical SHA mapping exists under R6 |
| existing manifest | HISTORICAL_NON_SEMANTIC_CARRIER; REQUIRES_FUTURE_BRIDGE | contract exists but members never materialized |

## Predicate blocker decision

Full semantic materialization is not safe. Feature/bucket ownership,
walk-forward training state, alias normalization, dtype/coercion, null behavior,
unknown categories, and missing columns can alter observation membership.

Family membership and canonical-name identity can be specified independently of
those rules. Therefore the appropriate architecture is layered:

```text
family membership authority
    -> candidate semantic-name identity
    -> predicate authority (later)
    -> direction authority (later)
```

## Next path

**PATH D3 — DIRECTION / PREDICATE AUTHORITY REVIEW REQUIRED**.

Identity remediation is scientifically defensible and M2 is recommended, but
no semantic authority is formally approved. Predicate rules that can change
membership and the operative direction interpretation remain unresolved, while
governance roles and quorum are also absent.

Recommended next milestone:

**MEETING 1D.1 — CANDIDATE SEMANTIC FACT RESOLUTION**

Meeting 1D.1 should resolve only the material predicate facts and D04
interpretation needed to support a later layered specification. It must
preserve the governance gate and must not materialize production identities.

Candidate adaptation introduced: **NO**.

Future confirmation outcomes accessed: **NO**.

Scientific family preserved: **YES**.

Scientific decisions approved: **NONE**.

Governance-dependent recommendations:

- remediation principle;
- M2 additive layered authority;
- ADR-0004 clarifying addendum;
- D03 decomposition;
- conceptual layered semantic identity model;
- existing-manifest disposition.

Implementation gate: **CLOSED**.
