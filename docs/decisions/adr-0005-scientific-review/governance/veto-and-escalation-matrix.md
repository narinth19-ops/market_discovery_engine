# ADR-0005 Veto and Escalation Matrix

This is a proposed governance template. No veto holder or escalation authority
is assigned by this document.

## Veto matrix

| Veto | Proposed holder | Trigger conditions | Non-overridable conditions | Initial escalation | Unresolved outcome |
|---|---|---|---|---|---|
| Scientific validity | Independent Statistical Reviewer | Invalid estimand-method binding, unsupported assumptions, invalid p-values, invalid multiplicity, incomplete validation | Validity not demonstrated; prohibited source used; unresolved Type-I error failure | Lead Scientific Owner and independent review panel | Decision remains BLOCKED; ADR cannot be accepted |
| Custody | Data Custody Authority | Ineligible input, missing provenance, unauthorized revision/access, identity mismatch, premature exposure | Eligibility or immutable provenance cannot be established | ADR Acceptance Authority with independent custody review | Input/run remains unauthorized; execution or release stops |
| Exposure | Exposure Authority | Suspected peeking, unsafe telemetry, missing/altered audit evidence, unauthorized result access | Exposure integrity cannot be established | Incident review authority and ADR Acceptance Authority | Run/release remains stopped pending approved invalidation decision |
| Acceptance | ADR Acceptance Authority or required acceptance member | Incomplete decisions, approvals, checklist, conflicts, or veto clearance | Any mandatory approval absent; any non-overridable veto active | Defined governance escalation panel | ADR remains PROPOSED |

## Scientific validity veto

### May veto

An assigned independent statistical reviewer under the approved authority
model.

### Trigger conditions

- the test does not target the approved estimand;
- candidate-level p-value validity is not demonstrated;
- dependence assumptions are unsupported;
- evidence sufficiency is incompatible with inference validity;
- non-evaluable handling threatens family-wise validity;
- Holm mechanics are incomplete or incorrect;
- validation evidence is missing; or
- a forbidden decision source influenced selection.

### Cannot be overridden

An unresolved validity failure cannot be overridden by schedule, majority
preference, publication need, implementation availability, or expected output.

### Escalation

Return the decision for revision, commission additional independent review, or
record the decision as BLOCKED. Escalation may resolve evidence or scope; it
may not declare an unproven method valid.

## Custody veto

### May veto

An assigned Data Custody Authority under the approved authority model.

### Trigger conditions

- eligibility cutoff cannot be verified;
- source availability or provenance is incomplete;
- data changed after lock without authorized new identity;
- unauthorized access occurred;
- input identity does not match locked bytes or canonical content; or
- execution targets an unlocked or substituted input.

### Cannot be overridden

Unresolved eligibility, provenance, immutability, or input-identity failure
cannot be waived into a valid independent-confirmation run.

### Escalation

Obtain independent custody review, create a valid new input/run where allowed,
or keep execution blocked. Escalation cannot relabel exposed data as unseen.

## Exposure veto

### May veto

An assigned Exposure Authority under the approved authority model.

### Trigger conditions

- intermediate result exposure is suspected;
- result-bearing telemetry is accessible before sealing;
- audit records are missing, altered, or unverifiable;
- access controls were bypassed; or
- no-peeking attestation cannot be completed.

### Cannot be overridden

Release cannot continue while exposure integrity is unresolved. Governance
convenience cannot erase or suppress an exposure record.

### Escalation

Stop execution or release, preserve evidence, conduct independent incident
review, and refer scientific consequences to the approved invalidation
authority. The exposure authority does not silently select invalidation scope.

## Acceptance veto

### May veto

Any mandatory acceptance authority or approval role identified by the approved
quorum policy.

### Trigger conditions

- blocking decisions remain OPEN or BLOCKED;
- required owners or reviewers did not sign off;
- a mandatory veto remains active;
- conflicts or recusals are unresolved;
- prohibited-source attestations are incomplete; or
- acceptance criteria are not met.

### Cannot be overridden

ADR-0005 cannot become Accepted without every mandatory independent approval
and resolution of all non-overridable vetoes.

### Escalation

Return the ADR for revision or additional review. Until resolved, status
remains PROPOSED and the implementation gate remains CLOSED.

## Unresolved disagreement handling

1. Record the disagreement and affected decisions.
2. Preserve each rationale and evidence set.
3. Suspend dependent approvals.
4. Apply conflict and recusal rules.
5. Seek an additional independent review if allowed.
6. Resolve factual or specification ambiguity through documented evidence.
7. If scientific validity, custody integrity, or exposure integrity remains
   unresolved, retain the veto and BLOCKED status.

No escalation path may manufacture consensus or silently remove an objection.
