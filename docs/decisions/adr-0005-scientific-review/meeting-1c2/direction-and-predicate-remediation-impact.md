# Direction and Predicate Remediation Impact

## Direction consequence

Historical direction is exactly reconstructable for all 374 canonical names:

```text
reference_direction = sign(frozen validation mean_return)
```

The frozen rule yields `+1` for all 374, with no zero, non-finite, missing, or
duplicate case. Its provenance is fully established by the content-identified
S04 input and Generation 2 R3 preregistration.

This does not establish “direction for confirmation SHA X.” No actual SHA X set
was materialized and no bridge exists. It also does not approve the historical
outcome-derived direction for ADR-0005 confirmation. D04 requires both identity
remediation and an explicit scientific interpretation of ADR-0004's direction
freeze.

## Predicate ambiguity inventory

| ambiguity | can change membership? | classification | required treatment |
|---|---|---|---|
| SHA-to-canonical-name association | yes, substitutes whole candidate | SCIENTIFICALLY_MATERIAL and IDENTITY_MATERIAL | new authority decision; never infer |
| upstream feature/bucket producer and version | yes | SCIENTIFICALLY_MATERIAL and IDENTITY_MATERIAL | bind exact feature contract/provenance |
| walk-forward training state used for regime/bucket boundaries | yes | SCIENTIFICALLY_MATERIAL | freeze historical-equivalent rule prospectively |
| session and ATR alias normalization | yes | SCIENTIFICALLY_MATERIAL | specify the traced validation mapping explicitly |
| generic resolver versus walk-forward filter path | yes | SCIENTIFICALLY_MATERIAL | select through authority, not current-code convenience |
| pandas dtype/coercion behavior | yes in mixed/string/numeric cases | SCIENTIFICALLY_MATERIAL and IDENTITY_MATERIAL | define explicit types and comparisons |
| missing/nullable feature values | yes | SCIENTIFICALLY_MATERIAL | define fail/false/null policy |
| unknown categorical values | yes | SCIENTIFICALLY_MATERIAL | define closed vocabulary and failure semantics |
| absent feature columns | affects evaluability rather than valid-row membership | SCIENTIFICALLY_MATERIAL | fail closed under explicit schema |
| candidate dimension order during evaluation | no under pure conjunction | NON_MATERIAL scientifically; IDENTITY_MATERIAL for serialization | canonicalize and bind ordering |
| empty-filter behavior | no for the frozen non-empty family | IMPLEMENTATION_ONLY | prohibit invalid empty candidate |
| duplicate-dimension rejection | prevents ambiguous definitions | IDENTITY_MATERIAL | retain deterministic rejection |
| DataFrame copy/name mechanics | no | IMPLEMENTATION_ONLY | exclude from scientific identity |

Predicate semantics remain **PARTIALLY_RECONSTRUCTABLE**. Every uncertainty
that can alter membership must remain unresolved until explicitly approved; it
cannot be filled by whichever implementation happens to be current.

## Remediation interaction

An identity remediation event must bind each canonical candidate to an approved
predicate contract and later direction authority. Resolving only the identity
format would not close D03a or D04. Conversely, reconstructing predicates and
directions by historical name does not repair the absent confirmation identity
lineage.
