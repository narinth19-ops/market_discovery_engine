# Reviewer Authority Map

Every reviewer-facing claim must carry exactly one of these labels.

| Label | Meaning | Permitted use |
|---|---|---|
| HISTORICALLY_PROVEN | Directly established by preserved historical evidence with traceable provenance | Describe what occurred; never extend it into prospective authority |
| ADR_NORMATIVE_AUTHORITY | Required by an accepted ADR | Treat as binding unless superseded by formal governance |
| RECONSTRUCTED_REPOSITORY_FACT | Recovered from repository artifacts but not itself accepted normative authority | Use as factual input subject to traceability limits |
| PROPOSED_FOR_ADJUDICATION | A candidate prospective interpretation or mechanic awaiting this review | Evaluate neutrally; never present as historically authorized |
| OPEN_SCIENTIFIC_QUESTION | A scientific question without accepted resolution | Resolve only through the review recommendation |
| NOT_AUTHORITY | Context, convenience, commentary, or unsupported assertion | Do not rely upon for adjudication |

## Claim map

| Claim | Classification |
|---|---|
| Canonical timestamp storage uses UTC semantics within ADR-0001 scope | ADR_NORMATIVE_AUTHORITY |
| The 374 raw canonical identities form the intended primary confirmation family | ADR_NORMATIVE_AUTHORITY |
| Candidate identities, directions, and masks may not be adapted using confirmation data | ADR_NORMATIVE_AUTHORITY |
| Historical feature producers used the state/fitting behavior traced in Meeting 1D.2 | RECONSTRUCTED_REPOSITORY_FACT |
| R1 uses static historical numerical boundaries | PROPOSED_FOR_ADJUDICATION |
| R4-A uses a pre-frozen causal transformation rule with evolving past-only state | PROPOSED_FOR_ADJUDICATION |
| R4-A observation-by-observation mechanics are historical authority | NOT_AUTHORITY |
| Which model preserves the frozen scientific object | OPEN_SCIENTIFIC_QUESTION |
| Expected support, computational convenience, or desired confirmation count favors a model | NOT_AUTHORITY |

Historical facts constrain the review but do not silently authorize a
prospective transformation. Proposed mechanics do not become authority merely
because they are deterministic or implementable.
