# Null, Dtype, and Coercion Semantics

## Historical behavior

- raw price/feature arithmetic uses numeric pandas/NumPy values;
- rolling warm-up and unavailable previous-day levels yield null source values;
- range compression converts positive/negative infinity to missing;
- breakout division replaces zero ATR with missing;
- quantile fitting drops nulls and rejects an empty fitting population;
- categorical outputs use pandas category/object or string representations;
- session and ATR candidate tokens receive explicit alias normalization;
- other candidate tokens are case-sensitive exact values with no coercion;
- filter equality excludes ordinary missing/unmatched values;
- absent feature columns raise;
- duplicate predicate keys and malformed candidates are rejected;
- generic parser accepts unknown keys/values, while a closed confirmation
  grammar should not.

## Materiality

| issue | classification |
|---|---|
| numeric precision and boundary equality | SCIENTIFICALLY_MATERIAL |
| null/inf conversion before categorization | SCIENTIFICALLY_MATERIAL |
| category/object/string equality | REPRODUCIBILITY_MATERIAL and potentially scientific |
| case and alias normalization | SCIENTIFICALLY_MATERIAL |
| locale-dependent weekday label | REPRODUCIBILITY_MATERIAL and potentially scientific |
| DataFrame copy mechanics | IMPLEMENTATION_ONLY |
| predicate serialization order | REPRODUCIBILITY_MATERIAL, not sample-selection material under AND |

## Confirmation consequences

Repository authority does not decide whether an unassignable feature should
exclude one observation, mark evidence unsupported, invalidate candidate
evidence, or invalidate the run. Unknown key/value and absent required columns
should fail closed in any eventual contract, but the exact failure scope is a
scientific/governance decision.

Therefore null/unknown/missing behavior remains **SCIENTIFIC_DECISION_REQUIRED**
for F3. Pandas defaults cannot supply the decision.
