# ADR-0005 Authority Model Comparison

This document compares governance options for D01, D32, and D33. It does not
select an authority model or assign any person or organization.

## Comparison summary

| Model | Accountability | Independence | Veto capability | Conflict risk | Custody separation | Exposure separation | ADR acceptance implications |
|---|---|---|---|---|---|---|---|
| A — Single scientific owner | Concentrated and clear | Depends on external review | Usually limited unless separately defined | High concentration risk | Must be added separately | Must be added separately | Simple approval path but requires independent safeguards |
| B — Package ownership | Clear within packages | Varies by package | Package vetoes possible | Fragmentation and self-review risk | Can be separately assigned | Can be separately assigned | Requires integration authority and coupled-decision approvals |
| C — Review committee | Collective | Broader viewpoints | Committee or member veto must be defined | Diffuse accountability and coalition risk | May be represented separately | May be represented separately | Requires quorum, voting, recusal, and deadlock rules |
| D — Separation of duties | Role-specific | Strong structural independence | Multiple independent vetoes | Lower concentration; higher deadlock risk | Explicitly separate | Explicitly separate | Acceptance requires several independent approvals |
| E — Hybrid accountable owner | Lead plus package accountability | Independent review and control roles | Explicit domain vetoes possible | Complexity and informal-override risk | Separately controlled | Separately controlled | Requires a complete authority matrix and escalation path |

## Option A — Single Scientific Owner

- **Accountability:** One owner is accountable for overall scientific
  coherence and the complete ADR recommendation.
- **Independence:** Independent statistical review must exist outside the
  owner role.
- **Veto capability:** Statistical, custody, and exposure vetoes require
  separate definition; they do not arise automatically.
- **Conflict risk:** High if the owner participated in candidate selection,
  implementation, publication planning, or future-data access.
- **Custody separation:** The owner must not also modify and approve eligible
  future data.
- **Exposure separation:** The owner must not solely operate and audit
  result-bearing access.
- **ADR acceptance implications:** Acceptance can be administratively simple,
  but must not permit self-approval.

Reject this option if independent review, custody separation, exposure
separation, or conflict mitigation cannot be guaranteed.

## Option B — Package Ownership

- **Accountability:** Each scientific decision package has a named accountable
  owner.
- **Independence:** Each package requires an independent reviewer; coupled
  decisions require joint review.
- **Veto capability:** Package owners or reviewers may receive scoped vetoes,
  subject to an escalation model.
- **Conflict risk:** Owners may optimize their package without preserving
  end-to-end validity.
- **Custody separation:** Custody can be a separately owned package but must
  retain authority over eligibility.
- **Exposure separation:** Exposure prevention must remain independent of
  result-producing packages.
- **ADR acceptance implications:** A designated integration authority must
  establish coherence across all approved packages.

Reject this option if no one owns integration or mathematically coupled
decisions can be approved independently.

## Option C — Review Committee

- **Accountability:** Decisions are collectively reviewed under a formal
  quorum.
- **Independence:** Multiple perspectives are available, but committee
  membership alone does not constitute independent review.
- **Veto capability:** Voting thresholds and individual veto rights must be
  explicit.
- **Conflict risk:** Accountability may become diffuse; conflicted voting
  blocs may influence decisions.
- **Custody separation:** The custody authority should not be outvoted on
  eligibility or custody-integrity findings.
- **Exposure separation:** The exposure authority should retain independent
  incident and stop-run powers.
- **ADR acceptance implications:** Quorum, recusal, minority objections, and
  deadlock resolution must be recorded.

Reject this option if meeting votes replace written scientific rationale or
individual accountability is absent.

## Option D — Separation of Duties

- **Accountability:** Scientific ownership, statistical review, custody,
  exposure audit, and acceptance are distinct roles.
- **Independence:** Structural independence is strongest under this model.
- **Veto capability:** Statistical validity, custody integrity, and exposure
  control can each have an independent veto.
- **Conflict risk:** Concentration risk is reduced, but unclear boundaries can
  create gaps or deadlock.
- **Custody separation:** Explicit and mandatory.
- **Exposure separation:** Explicit and mandatory.
- **ADR acceptance implications:** Acceptance requires evidence from multiple
  authorities plus an escalation procedure that cannot bypass scientific or
  custody invalidity.

Reject this option if distinct roles exist only nominally or no deadlock
procedure is defined.

## Option E — Hybrid Accountable Owner

- **Accountability:** Package owners hold scoped accountability while a lead
  owner integrates the complete scientific contract.
- **Independence:** Independent statistical, custody, and exposure authorities
  remain outside the integration role.
- **Veto capability:** Domain vetoes can be explicit without removing the lead
  owner's coordination responsibility.
- **Conflict risk:** Complexity may permit informal overrides or ambiguous
  final authority.
- **Custody separation:** Custody remains independently controlled.
- **Exposure separation:** Exposure prevention and audit remain independently
  controlled.
- **ADR acceptance implications:** A complete approval matrix, veto matrix,
  recusal policy, and escalation path are required.

Reject this option if the lead owner can bypass independent objections or the
authority matrix is incomplete.

## Decision requirement

Selection of any option requires a governance decision record, conflict
review, named authorities, independent review, and explicit approval and veto
semantics. No option is selected by this comparison.
