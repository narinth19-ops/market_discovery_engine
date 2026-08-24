# Joint Scientific Decision Matrix

The twelve rows are model/estimand families, not ranked alternatives. `h`, `g`,
weights, support, and direction remain placeholders that must be frozen.

| Pair | Outcome | Estimand | Direction | Horizon | Norm | D05 | D06 | Support dependency | Claim | Continuity / ADR | Identity dependencies | Review / readiness |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P1-M | M1 unsigned return | E-M | DIR-A | constitutive | NORM-0/F | part | part | supported-month population | CLAIM-A+C | partial / addendum | outcome,h,price,g,weights,support | joint / conditional |
| P1-O | M1 | E-O | DIR-A | constitutive | NORM-0/F | constrained | constrained | occurrence validity | CLAIM-A | partial / addendum | outcome,h,price,occurrence population | joint / conditional |
| P1-S | M1 | E-S | DIR-A | constitutive | NORM-0/F | sign functional | constrained | occurrence/month population | unsigned sign balance | partial / addendum | outcome,h,sign,population | joint / conditional |
| P2-M | M2 directional return | E-M | DIR-B/C + D04 | constitutive | NORM-0/F | part | part | supported-month population | CLAIM-B+C | partial / addendum | M1 facts,D04,g,weights,support | joint / conditional |
| P2-O | M2 | E-O | DIR-B/C + D04 | constitutive | NORM-0/F | constrained | constrained | occurrence validity | CLAIM-B | partial / addendum | M1 facts,D04,population | joint / conditional |
| P2-S | M2 | E-S | DIR-B/C + D04 | constitutive | NORM-0/F | sign functional | constrained | occurrence/month population | directional sign balance | partial / addendum | M1 facts,D04,sign,population | joint / conditional |
| P3-M | M3 barrier payoff | E-M | intrinsic + D04 | barrier H | ATR state | part | part | supported-month population | CLAIM-D+C | strong if proved / conditional | barriers,H,D04,ATR,g,weights | joint / provenance needed |
| P3-O | M3 | E-O | intrinsic + D04 | barrier H | ATR state | constrained | constrained | occurrence validity | CLAIM-D | strong if proved / conditional | barriers,H,D04,ATR,population | joint / provenance needed |
| P3-S | M3 | E-S | intrinsic + D04 | barrier H | ATR state | sign functional | constrained | occurrence/month population | barrier win-loss balance | strong if proved / conditional | barriers,H,D04,ATR,sign | joint / provenance needed |
| P4-M | M4 normalized/relative | E-M | model-specific | constitutive | material | part | part | supported-month population | CLAIM-D+C | new unless proved / amendment | transform,state,h,g,weights,support | joint / claim review |
| P4-O | M4 | E-O | model-specific | constitutive | material | constrained | constrained | occurrence validity | CLAIM-D | new unless proved / amendment | transform,state,h,population | joint / claim review |
| P4-S | M4 | E-S | model-specific | constitutive | material | sign functional | constrained | occurrence/month population | transformed sign balance | new unless proved / amendment | transform,state,h,sign,population | joint / claim review |

All rows are `IDENTIFIABLE_WITH_REFERENCED_AUTHORITIES` only after the named
authorities are frozen. None is currently independently approvable.
