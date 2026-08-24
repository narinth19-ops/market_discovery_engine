# ADR-0005 Decision Records

Every OPEN scientific decision must have one decision record.

## Naming convention

```text
D<two-digit-id>-<short-kebab-case-name>.md
```

Examples:

```text
D02-candidate-estimand.md
D09-candidate-inference-method.md
D20-non-evaluable-policy.md
D21-holm-procedure.md
```

## Amendment rules

- Do not overwrite an approved historical decision.
- Amendments require a new recorded review and approval evidence.
- A scientifically material amendment requires a new statistical contract
  identity and, after data lock, a new confirmation run identity.
- Do not mark a decision `FROZEN` before ADR-0005 acceptance.
- Meeting notes do not substitute for a decision record.

## Prohibitions

- Do not record future confirmation outcomes or result-bearing intermediates.
- Do not use Generation 1 outcomes, candidate rankings, desired confirmation
  counts, or publication objectives to resolve a decision.
- Do not resolve scientific decisions from available code, library defaults,
  test convenience, performance convenience, or existing field names.
- Do not encode an unresolved method or threshold in documentation examples.
