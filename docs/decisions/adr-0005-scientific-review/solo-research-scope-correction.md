# ADR-0005 Solo-Research Scope Correction

## Status

**PROPOSED SCOPE CORRECTION**

This document corrects governance requirements only. It does not approve any
unresolved statistical decision, accept ADR-0005, open implementation, or
authorize confirmation execution.

## Project purpose

Market Discovery Engine is a private quantitative research system whose
primary purpose is to discover, test, and independently confirm candidate
market properties or edges for the owner's own research use. It does not seek
academic publication, regulatory certification, or a claim of external
independent scientific review.

## Corrected definition of independent confirmation

Independent confirmation SHALL mean that:

1. confirmation data were not used for discovery or method selection;
2. the candidate family was frozen before confirmation exposure;
3. candidate semantics were frozen before confirmation exposure;
4. statistical methods and decision rules were frozen before exposure;
5. horizon and stopping rules were frozen before exposure;
6. multiplicity treatment was frozen before exposure; and
7. no result-bearing interim information was used to adapt the procedure.

It SHALL NOT require an external human reviewer, review committee,
organizationally separate custodian, organizationally separate exposure
auditor, or external scientific-validation claim.

## Governance model

The model proposed for formal review is **SOLO RESEARCH GOVERNANCE WITH
PRE-EXECUTION METHOD FREEZE**. The project owner MAY fulfill scientific,
custody, exposure, and acceptance authorities provided that decisions are
recorded before eligible outcomes are inspected; Git preserves the timeline;
scientifically material rules are immutable per run; future results never
revise the active contract; automated verification fails closed; and claims do
not assert external human review.

AI-assisted analysis MAY provide adversarial critique, mathematical checks,
simulation-design assistance, implementation review, and consistency review.
It MUST NOT be represented as external independent human review.

## External reviewer status

External review is OPTIONAL additional assurance. It is not a prerequisite to
resolve D03a or D02/D03b/D04/D05/D06, accept a solo-research statistical
contract, or open implementation after all scientific decisions are frozen.

Earlier documents requiring a real external reviewer are **HISTORICAL
STRONGER-GOVERNANCE PROPOSALS — NOT CURRENT MANDATORY CRITICAL PATH**. They
remain preserved as provenance.

## Custody and exposure controls

External personnel are not mandatory. Minimum controls SHALL include immutable
future-input content identity, explicit eligibility cutoff, recorded
provenance, no result access before contract freeze, deterministic access/run
records where technically feasible, result sealing before human inspection,
and a new run identity for scientifically material data or method changes.

If those controls cannot establish integrity, the owner MUST classify the run
invalid rather than relax them silently.

## Claim boundary

The project MAY claim “independent confirmation on preregistered unseen data”
only when data and method independence conditions hold. It MUST NOT claim
“externally independently scientifically reviewed” unless a qualifying review
actually occurred.

## Decisions still scientifically unresolved

D03a F3 semantics; D02 estimand; D03b observation outcome; D04 direction; D05
within-month aggregation; D06 across-month aggregation; D07 representation;
candidate-level inference; dependence; horizon; sufficiency; non-evaluable
handling; Holm mechanics; dispositions; and invalidation remain unresolved.
Removing external review resolves none of them.

## Revised critical path

```text
Solo-research scope correction
  -> resolve D03a F3 semantics
  -> resolve D02/D03b/D04/D05/D06
  -> resolve numeric representation
  -> resolve inference and dependence
  -> resolve horizon and evidence sufficiency
  -> resolve complete-family Holm/non-evaluable/disposition rules
  -> outcome-independent calibration and feasibility checks
  -> ADR-0005 acceptance for solo research
  -> Statistical Contract Freeze
  -> Future Data Eligibility Lock
  -> confirmation execution
  -> sealed family result release
```

## Historical baseline

Commit `dd33eb65a9de38c625ce77d822f91c19942e0d7d` remains the historical
pre-review baseline. This correction supersedes only mandatory external-review
requirements, not scientific-integrity safeguards or unresolved decisions.
