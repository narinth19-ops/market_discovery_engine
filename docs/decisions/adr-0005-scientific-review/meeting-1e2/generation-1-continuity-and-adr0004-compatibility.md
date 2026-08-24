# Generation 1 Continuity and ADR-0004 Compatibility

| Model/pair family | Continuity | ADR-0004 relationship | Primary eligibility |
|---|---|---|---|
| M1 + E-M/E-O/E-S | PARTIAL_CONTINUITY; forward return exists historically but family binding is unproved | REQUIRES_CLARIFYING_ADDENDUM | PRIMARY_CONFIRMATION_ELIGIBLE after joint freeze |
| M2 + E-M/E-O/E-S | PARTIAL_CONTINUITY; direction must come from D04 | REQUIRES_CLARIFYING_ADDENDUM | PRIMARY_CONFIRMATION_ELIGIBLE after D04 and joint freeze |
| M3 + E-M/E-O/E-S | STRONG_CONTINUITY only with exact generator provenance; otherwise PARTIAL | PRESERVES_ADR0004 only with proven mapping, otherwise REQUIRES_CLARIFYING_ADDENDUM | PRIMARY_CONFIRMATION_ELIGIBLE conditionally |
| M4 + E-M/E-O/E-S | NEW_CONFIRMATION_TARGET unless normalization provenance is proved | likely MATERIALLY_AMENDS_ADR0004 when target changes | requires explicit claim review; otherwise SECONDARY_ANALYSIS_ONLY |
| transaction-cost-adjusted realization | NEW strategy target | MATERIALLY_AMENDS or lies outside ADR-0004 claim | STRATEGY_ANALYSIS_ONLY |

No pair is classified `CONFLICTS_WITH_ADR0004` merely by formula. Conflict
arises if it adapts family/direction, uses exposed outcomes, or falsely claims
historical continuity. A clarifying addendum may state an unresolved semantic
choice but cannot create a new family or reverse direction.

Scientific identifiability is currently **IDENTIFIABLE_WITH_REFERENCED_AUTHORITIES
IN PRINCIPLE, NOT YET FROZEN**. A scientist cannot yet determine exact
`theta_c` from the current contract alone.
