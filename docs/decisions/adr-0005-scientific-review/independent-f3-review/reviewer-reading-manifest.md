# Minimal Authoritative Reading Set

Do not inspect the full repository. Read only the items below and only for the
listed purpose. Repository implementation is excluded because it is not needed
to decide the semantic question.

| Order | Reading item | Purpose | Authority level | Content class | Reviewer action |
|---:|---|---|---|---|---|
| 1 | `docs/decisions/ADR-0001-canonical-utc-timestamp-storage.md`, Decision and Invariants passages (lines 30–45, 81–89) | Establish canonical UTC meaning where temporal boundaries are discussed | Accepted ADR | ADR_NORMATIVE_AUTHORITY | Apply UTC semantics; do not infer F3 model choice |
| 2 | `docs/decisions/ADR-0004-generation-1-claim-boundary-and-independent-confirmation.md`, Future Confirmation Data (71–85), Family (87–109), Permitted/Prohibited (114–127), Future Architecture (180–220), Prohibited Shortcuts (250–263), Acceptance (378–396) | Establish frozen family, candidate preservation, no adaptation, quarantine, and independent-confirmation boundary | Accepted ADR | ADR_NORMATIVE_AUTHORITY | Treat these constraints as non-negotiable |
| 3 | `meeting-1d1/observation-selection-authority-trace.md`, `predicate-semantic-inventory.md`, and `upstream-feature-semantic-authority.md` | Reconstruct the factual candidate predicate and upstream semantic ownership | Review reconstruction | RECONSTRUCTED_REPOSITORY_FACT | Check whether the reconstruction supports the stated semantic alternatives |
| 4 | `meeting-1d2/feature-producer-authority-trace.md`, `feature-state-recovery-review.md`, `regime-bucket-fitting-authority.md`, and `temporal-and-timezone-semantics.md` | Reconstruct historical feature production, state, fitting, and time semantics | Review reconstruction | RECONSTRUCTED_REPOSITORY_FACT | Distinguish observed implementation facts from prospective authority |
| 5 | `meeting-1d3/f3-scientific-decision-surface.md`, `f3-model-comparison.md`, `prospective-state-and-initialization-contract.md`, and `regime-threshold-application-review.md` | Define the prospective F3 alternatives and unresolved decision surface | Proposal for review | PROPOSED_FOR_ADJUDICATION | Evaluate proposals; do not treat them as historical authorization |
| 6 | `meeting-1d4/r1-static-boundary-scientific-review.md`, `r4-prospective-refit-scientific-review.md`, `semantic-continuity-and-counterfactual-review.md`, and `static-vs-dynamic-semantic-authority.md` | Compare R1 and R4-A scientifically and expose their strongest objections | Comparative analysis | PROPOSED_FOR_ADJUDICATION | Adjudicate without assuming either analysis is preferred |
| 7 | All nine files under `meeting-1d5/` | Supply neutral cases, counterfactuals, adaptation tests, hybrid rules, and an empty decision form | Adjudication packet | PROPOSED_FOR_ADJUDICATION | Address both alternatives and complete the required reasoning |
| 8 | `decisions/D03a-candidate-observation-selection-authority.md` | Record the unresolved decision and governance status | Active decision record | OPEN_SCIENTIFIC_QUESTION | Recommend only; do not approve or change status |

## Exclusions

Do not follow links into candidate performance artifacts, rankings, result
tables, simulations chosen after observing outcomes, source code, or future
confirmation material. The ADR-0004 line ranges above avoid contextual
Generation 1 result values that are unnecessary for this adjudication.

Reviewer-safe summaries required: **NO**. The manifest already limits ADR-0004
to normative passages and excludes the only Meeting 1D.1 document mentioning a
historical result field (`d04-direction-authority-resolution.md`). If any listed
file is later amended to contain prohibited values, stop and create a separately
identified reviewer-safe summary before review.
