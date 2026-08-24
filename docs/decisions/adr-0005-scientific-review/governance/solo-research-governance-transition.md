# Solo-Research Governance Transition

## Previous governance model

The pre-review baseline proposed a hybrid accountable-owner model with external
scientific review and stronger separation-of-duties safeguards as mandatory.

## Reason for correction and current intended use

The project is private owner-operated quantitative research, not an academic,
regulatory, or externally validated scientific program. Independence concerns
data and frozen-method separation from discovery outcomes, not organizational
independence.

## Controls retained

Preregistration, immutable contract/input/run identities, candidate-family and
semantic freeze, unseen-data eligibility, no peeking, fixed stopping,
multiplicity integrity, sealed result release, deterministic verification,
incident preservation, and fail-closed invalidation remain mandatory.

## Controls made optional

External statistical reviewer, committee approval, separate human custodian,
separate human exposure auditor, and external-review sign-off become optional
assurance rather than mandatory gates.

## Claims

Removed: any implication of external independent scientific review or
organizational separation. Retained: independent confirmation on
preregistered unseen data when data/method independence is proved.

## Risks and mitigations

Solo governance increases self-review, undisclosed access, and unilateral gate
risk. Mitigate with complete pre-exposure records, Git provenance, automated
fail-closed checks, immutable identities/logs, sealed outputs, explicit new-run
rules, adversarial AI/mathematical review, and invalidation when integrity
cannot be proved.

## Conditions for later external review

External review should be reconsidered for external publication or claims,
regulatory/third-party reliance, unresolved high-impact methodological dispute,
insufficient solo control evidence, or a claim explicitly invoking external
validation.

## Decision status and gate effect

Status: **PROPOSED — SOLO-RESEARCH GOVERNANCE REVISION**. External review is no
longer a mandatory blocker, but scientific decisions remain unresolved.

**Implementation gate remains CLOSED.**

## Consistency classification of retained reviewer language

- `governance/` documents predating this transition, Meeting 1A–1E.3 records,
  and the pre-review freeze are **HISTORICAL RECORD — RETAIN**.
- `independent-f3-review/`, `independent-review-governance/`, and
  `reviewer-acquisition/` are **OPTIONAL CURRENT CONTROL — RETAIN**, with their
  former mandatory status preserved only as historical provenance.
- `README.md`, this transition, the scope correction, and D01/D32/D33 are the
  current scope surfaces. Their former unconditional external-person
  requirements were **CURRENT CONTRADICTIONS — CORRECTED**.

No retained historical sentence overrides the later scope correction.
