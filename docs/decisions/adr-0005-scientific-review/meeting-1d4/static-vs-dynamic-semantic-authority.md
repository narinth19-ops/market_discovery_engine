# Static versus Dynamic Semantic Authority

## Interpretation S — static semantic preservation

The recovered numerical regime boundaries are part of each candidate's frozen
meaning. `atr_regime=high` means ATR above the historical high threshold,
regardless of later distribution shifts. Changing a boundary changes the
candidate mask.

## Interpretation T — transformation-rule preservation

The expanding past-only quantile algorithm and category labels are the frozen
meaning. `atr_regime=high` means the upper historical-rule tertile under the
state available at classification time. Deterministic prospective updates do
not change the candidate; they instantiate its rule.

## Authority analysis

History proves both exact fitted state and the expanding prior-state algorithm.
Generation 1 used evolving year-specific boundaries, so history does not prove
that a single final boundary set alone was the candidate definition. It also
does not prove a prospective continuation rule beyond the historical study.

ADR-0004 requires preservation of identity, mask and direction, but does not
state whether mask preservation means fixed numerical thresholds or preserved
causal transformation semantics. Its deferred mask inventory confirms that the
executable interpretation was not frozen.

Therefore:

- history: supports both S-state and T-algorithm provenance;
- ADR-0004: freezes the requirement, not S versus T;
- ADR-0005: must make a **NORMATIVE_SCIENTIFIC** choice.

Additional repository search cannot resolve this ambiguity unless a previously
unknown contemporaneous authority document explicitly defines mask semantics.
