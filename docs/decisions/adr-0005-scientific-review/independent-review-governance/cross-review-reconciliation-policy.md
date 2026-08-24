# Cross-Review Reconciliation Policy

Compare sealed Track A and B outputs only after initial recommendations exist.

| State | Meaning / action |
|---|---|
| COMPATIBLE | identities and semantics compose; send both to governance |
| COMPATIBLE_WITH_CONSTRAINT | compose only with an explicit preregistered constraint; reviewer confirms |
| REQUIRES_SECONDARY_REVIEW | specialist or fresh reviewer must examine a material interaction |
| REQUIRES_REOPENING_DECISION | selected packages cannot compose; reopen only affected scientific decision with firewall intact |
| CONFLICTS_WITH_ADR0004 | stop; governance determines amendment/rejection before any execution |

Examples include F3 state incompatible with normalization, direction authority
incompatible with predicate semantics, or a material ADR amendment. Do not
resolve conflict by choosing whichever output promises better results.
