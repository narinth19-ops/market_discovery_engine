# R4 Prospective Refit Scientific Review

R4 status: **SCIENTIFICALLY_PLAUSIBLE BUT UNDERSPECIFIED**

## Variants

| variant | relation to history | status |
|---|---|---|
| R4-A expanding prior-only refit | matches the historical fitting form | plausible |
| R4-B fixed rolling lookback | no frozen historical analogue for this family | unsupported without new rationale |
| R4-C scheduled refit | historical yearly schedule exists, but prospective schedule/cutoff is not authorized | plausible only after specification |
| R4-D other | no authority | unsupported |

R4-A is the strongest R4 candidate. It needs exact initialization, minimum
history, update frequency/order, quantile method, duplicate-boundary behavior,
revision policy, shared state and failure semantics. The classified observation
must use prior state and may update state only afterward.

## Scientific interpretation

If future volatility doubles, `atr_regime=high` continues to mean the upper
tertile relative to expanding past market state. Range compression and
Parkinson regimes likewise retain relative, state-conditioned meanings. This
preserves category balance conceptually but changes absolute numerical
boundaries over time.

## Properties

- semantic continuity: strong under Interpretation T;
- prospective validity: causal if prior-only and pre-frozen;
- state complexity: substantial but auditable;
- initialization sensitivity: material;
- revision sensitivity: state sequence can propagate revisions;
- cross-candidate consistency: strong if one shared authority is enforced;
- adaptation risk: no adaptation if the exact rule is frozen prospectively,
  but candidate adaptation if chosen/changed after exposure;
- assumption burden: relative transformation meaning is the candidate concept;
- estimand population: time-varying relative regimes;
- identity: initialization, transition and every sealed state sequence require
  distinct lineage.

## ADR-0004 question

ADR-0005 can add a prospective refitting rule only as an explicit new F3
scientific decision. “Past-only” proves temporal causality, not permission under
ADR-0004. Whether R4 preserves or changes the candidate depends on the unresolved
S/T interpretation.

## Hard constraints

R4-A violates no hard constraint if fully specified and frozen. R4-B/D lack
historical or scientific justification and are not current finalists.
