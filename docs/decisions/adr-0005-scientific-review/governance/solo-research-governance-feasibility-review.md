# ADR-0005 Solo-Research Governance Feasibility Review

- Review status: **COMPLETE**
- Review type: Documentation-only feasibility review
- D01: **NOT APPROVED**
- D32: **NOT APPROVED**
- D33: **NOT APPROVED**
- Authority assigned: **NO**
- Implementation gate: **CLOSED**

## Purpose

This review determines which ADR-0005 governance separations require distinct
people and which may be achieved through technical or procedural controls in a
project operated primarily by one researcher.

The term independent confirmation in ADR-0004 primarily requires evidence
independent of Generation 1 discovery and researcher exposure. It does not, by
itself, require every governance role to be held by a different person.
Nevertheless, some judgments cannot be made independent merely by hashing,
logging, or automating them.

This review recommends a minimum model for future consideration. It does not
approve that model or assign any role.

## Independence phases

### 1. Before scientific-method selection

The principal threats are outcome-informed method choice, unresolved
assumptions, and self-review of the estimand and inference design. Automation
can prove what was recorded, but cannot establish that the scientific method
is valid.

### 2. Before future-data exposure

The scientific contract, candidate direction, horizon, evidence rules, and
analysis plan must be frozen. This is the last point at which independent
statistical criticism can change the method without contaminating the
confirmation claim.

### 3. During execution

The principal threats are peeking, discretionary retries, data substitution,
selective failure handling, and unrecorded parameter changes. Strong technical
separation can control these threats without requiring a different person to
operate every step.

### 4. Before scientific claim or publication

The principal threats are invalid lineage, suppressed failures, exposure
incidents, and claims exceeding the accepted contract. Independent
reproduction or audit can strengthen credibility, but cannot retroactively
repair a method selected after outcome exposure.

## Role-by-role feasibility conclusions

### Lead Scientific Owner — Classification C

**MAY BE COMBINED WITHOUT MATERIAL SCIENTIFIC RISK** with other scientific
package-owner roles in a solo project.

- **Scientific reason:** Integration and authorship of the preregistration are
  accountable scientific functions, not inherently independent-review
  functions.
- **Threat controlled:** Inconsistent decisions and unowned cross-package
  assumptions.
- **Conflict if combined:** The lead may become attached to their own design
  and underweight objections.
- **Automation mitigation:** Decision records, dependency checks, immutable
  preregistration, and contract identity freeze preserve what was decided but
  cannot validate the scientific reasoning.
- **Residual risk:** Author bias remains and requires independent statistical
  review before future-data exposure.
- **Claim consequence:** Combination is defensible only if the lead cannot
  override the required pre-execution statistical review or change the frozen
  contract after data exposure.

### Scientific Package Owners — Classification C

**MAY BE COMBINED WITHOUT MATERIAL SCIENTIFIC RISK** with the Lead Scientific
Owner in a genuinely solo project.

- **Scientific reason:** Separate package ownership improves administration
  but does not itself make scientific judgments independent.
- **Threat controlled:** Missing ownership and incompatible package decisions.
- **Conflict if combined:** One researcher controls all design choices.
- **Automation mitigation:** Coupling matrices, complete decision records, and
  frozen dependencies reduce omission and silent drift.
- **Residual risk:** The same researcher may select mutually reinforcing
  assumptions.
- **Claim consequence:** Acceptable only with independent pre-exposure review
  of the integrated contract, not merely package-by-package self-signoff.

### Independent Statistical Reviewer — Classification A

**MUST BE AN INDEPENDENT PERSON OR EXTERNAL AUTHORITY** for the minimum model
recommended by this review.

- **Scientific reason:** Validity of the estimand, dependence assumptions,
  candidate p-values, non-evaluable handling, and multiplicity procedure
  requires scientific judgment that deterministic automation cannot supply.
- **Threat controlled:** Self-confirming method selection, overlooked invalid
  assumptions, and analysis choices optimized for expected results.
- **Conflict if combined:** The method author becomes the sole judge of the
  method's validity.
- **Automation mitigation:** Formal specifications, simulations, reference
  vectors, and reproducible calculations support review but do not replace it.
- **Residual risk:** An external reviewer may still miss flaws or lack context;
  scope, qualifications, conflicts, and objections must be recorded.
- **Claim consequence:** Review must occur before future-data exposure. A
  review performed only after execution cannot remove researcher degrees of
  freedom already exercised or restore an uncontaminated preregistration.

### Future-Data Custody Authority — Classification B

**MAY BE THE SAME PERSON WITH TECHNICAL/PROCEDURAL SEPARATION** when an
independent custodian is operationally unavailable.

- **Scientific reason:** Custody concerns are primarily whether data were
  eligible, immutable, quarantined, and uninspected, all of which can be
  materially evidenced by technical controls.
- **Threat controlled:** Early access, data substitution, revision selection,
  horizon extension, and unrecorded modification.
- **Conflict if combined:** The researcher both controls the data and benefits
  from a successful result.
- **Automation mitigation:** Cryptographic content identity, independent time
  anchoring, read restrictions, immutable storage, access logs, fixed
  eligibility rules, and sealed execution can substantially mitigate the
  conflict.
- **Residual risk:** A single researcher may have unlogged side-channel access
  or may create the locked dataset after informal inspection.
- **Claim consequence:** Solo custody is defensible only when the lock is
  externally time-evidenced or otherwise independently verifiable and occurs
  after contract freeze but before any result-bearing access. If that evidence
  cannot be established, external custody becomes necessary.

### Independent Custody Reviewer — Classification D

**ROLE MAY BE REPLACED BY AN AUTOMATED/IMMUTABLE CONTROL**, subject to later
verification of the control design.

- **Scientific reason:** The core custody assertions are factual lineage and
  access assertions rather than selection of a statistical method.
- **Threat controlled:** Self-attested eligibility, mutable data, missing
  provenance, and concealed access.
- **Conflict if combined:** The custodian would review their own custody
  actions.
- **Automation mitigation:** Immutable third-party timestamps, content hashes,
  append-only access evidence, read-once sealed jobs, and deterministic
  verification can substitute for continuous human review.
- **Residual risk:** Controls may omit off-system copies or be configured after
  exposure. A later claim reviewer must examine control evidence.
- **Claim consequence:** An external custody person is not inherently required
  if custody evidence is independently verifiable. Absence of verifiable
  controls blocks the independent-confirmation claim.

### Exposure Authority — Classification B

**MAY BE THE SAME PERSON WITH TECHNICAL/PROCEDURAL SEPARATION** if peeking
prevention is enforced rather than merely promised.

- **Scientific reason:** During execution, preventing result access is more
  important than assigning a title to a second person.
- **Threat controlled:** Interim p-value, support, ranking, effect, and
  disposition exposure.
- **Conflict if combined:** The researcher may disable controls, inspect logs,
  or reinterpret telemetry.
- **Automation mitigation:** Sealed automated execution, result suppression,
  least-privilege access, immutable exposure logging, and family-level release
  gates can materially limit discretion.
- **Residual risk:** The system operator may retain privileged or side-channel
  access. The control design must identify and constrain that access.
- **Claim consequence:** If the researcher can inspect result-bearing state
  before family sealing without an independently detectable trace, the solo
  model is not defensible.

### Independent Audit Reviewer — Classification D

**ROLE MAY BE REPLACED BY AN AUTOMATED/IMMUTABLE CONTROL** during execution,
but audit evidence must be reviewable before the claim is released.

- **Scientific reason:** Continuous human observation is unnecessary when the
  system produces tamper-evident execution and exposure evidence.
- **Threat controlled:** Deleted incidents, altered logs, selective result
  release, and unverifiable execution history.
- **Conflict if combined:** The operator could audit their own mutable records.
- **Automation mitigation:** Append-only or externally anchored logs, signed
  artifacts, sealed outputs, and deterministic replay reduce this conflict.
- **Residual risk:** Automation validates recorded events, not unrecorded
  off-system exposure. External claim review may still require inspection of
  the controls and evidence.
- **Claim consequence:** Independent post-hoc reproduction is useful here, but
  it is insufficient if evidence shows that peeking could occur undetectably.

### ADR Acceptance Authority — Classification B

**MAY BE THE SAME PERSON WITH TECHNICAL/PROCEDURAL SEPARATION** in a solo
project, provided acceptance cannot override mandatory external statistical
review or failed custody/exposure controls.

- **Scientific reason:** Administrative acceptance records completion of
  prerequisites; it need not constitute another independent scientific opinion.
- **Threat controlled:** Premature status change and implementation-gate
  opening.
- **Conflict if combined:** The author can declare their own process complete.
- **Automation mitigation:** Machine-checkable checklists, mandatory external
  reviewer evidence, immutable sign-off references, and gate conditions limit
  unilateral discretion.
- **Residual risk:** The researcher may misrepresent completion or interpret
  ambiguous conditions favorably.
- **Claim consequence:** Self-recorded acceptance is defensible only when all
  independent and technical prerequisites are objectively verifiable and no
  mandatory veto remains active.

## Control substitution analysis

| Control | What it can substitute for | What it cannot substitute for |
|---|---|---|
| Immutable preregistration | Separate person witnessing every design choice | Scientific review of whether choices are valid |
| Statistical contract identity freeze | Manual change-control custodian | Correctness of the frozen method |
| Future-input cryptographic identity | Repeated human byte-integrity checks | Proof that no copy was viewed before hashing |
| Data quarantine | Continuous organizational separation | Validity if the operator retains undetectable access |
| Access logging | Manual access observation | Events outside the logged system or mutable logs |
| Sealed automated execution | Separate human execution operator | Scientific validity of the executed contract |
| Result suppression before family sealing | Continuous exposure monitor | Protection when privileged side channels remain |
| Immutable exposure ledger | Independent continuous audit operator | Detection of events never captured by the ledger |
| Deterministic execution | Manual reproducibility checks | Validity of assumptions or absence of peeking |
| Independent post-hoc reproduction | Implementation correctness and artifact consistency review | Pre-exposure method independence or repair of peeking |
| External statistical review before exposure | Independent scientific-method challenge | Custody and runtime enforcement by itself |
| External statistical review after execution | Claim qualification and error discovery | Restoration of preregistration independence after outcomes exist |

## Post-hoc review insufficiency

Post-hoc review is insufficient for the Independent Statistical Reviewer role.
If the first external statistical review occurs after execution or exposure,
the reviewer cannot request method changes without converting the current run
into exploratory evidence. Approval of a changed method would require a new
contract and genuinely unseen future input.

Post-hoc review is also insufficient to cure:

- a contract changed after future-data exposure;
- undetectable interim result access;
- outcome-driven horizon or revision selection;
- candidate direction changes after exposure; or
- an invalid future-data eligibility boundary.

## Governance model assessment

### Model S1 — Single Researcher + Technical Separation

- **Scientific validity:** Possible in principle only if the method is already
  externally authoritative and leaves no unresolved judgment; that is not the
  current ADR-0005 state.
- **Claim credibility:** Limited because method authorship and validity review
  remain self-contained.
- **Peeking risk:** Can be materially reduced through sealed execution and
  immutable controls.
- **Researcher degrees of freedom:** Reduced after freeze, but insufficiently
  challenged before freeze.
- **Operational feasibility:** Highest.
- **External participants:** None.
- **Required automation:** Contract freeze, time anchoring, quarantine, access
  logging, sealed execution, suppression, exposure ledger, deterministic replay.
- **Unmitigated conflicts:** Sole scientific self-review and potentially
  self-attested custody.

**Assessment:** Not the minimum defensible model for the current unresolved
ADR-0005 scientific contract.

### Model S2 — Single Researcher + Pre-execution Independent Statistical Review

- **Scientific validity:** Defensible if the reviewer is qualified, independent,
  reviews the complete integrated contract, and resolves objections before
  future-data exposure.
- **Claim credibility:** Meaningfully stronger; scientific-method selection is
  externally challenged before it can be informed by confirmation outcomes.
- **Peeking risk:** Still depends on technical custody and sealed execution.
- **Researcher degrees of freedom:** Constrained by preregistration, external
  pre-exposure review, contract freeze, and new-run rules.
- **Operational feasibility:** Moderate and compatible with a primarily solo
  project.
- **Required external participants:** One real independent statistical reviewer
  or external statistical review authority before future-data exposure.
- **Required automation:** All S1 controls, plus immutable external review and
  sign-off evidence bound to the frozen contract.
- **Unmitigated conflicts:** Researcher retains custody and operational control;
  side-channel access remains a risk unless technical controls are independently
  verifiable.

**Assessment:** Minimum defensible model if custody and exposure controls meet
the strict conditions in this review.

### Model S3 — Single Researcher + Independent Statistical Review + Independent Future-Data Custody/Release

- **Scientific validity:** Strong, assuming the same method-validity standards
  as S2.
- **Claim credibility:** Highest of the three because method, data custody, and
  release have meaningful separation.
- **Peeking risk:** Lowest when the external custodian controls decryption or
  release until sealed execution.
- **Researcher degrees of freedom:** Strongly constrained before and during
  execution.
- **Operational feasibility:** Lowest; requires reliable external custody and
  release participation.
- **Required external participants:** Independent statistical reviewer plus an
  independent custodian or release authority.
- **Required automation:** Contract identity, custody identity, sealed
  execution, access audit, family sealing, deterministic release verification.
- **Unmitigated conflicts:** External-party qualification, continuity, and
  process failures; organizational complexity does not itself prove validity.

**Assessment:** Stronger where available, but not automatically necessary if S2
has independently verifiable custody and exposure controls.

## Minimum defensible recommendation

```text
MINIMUM DEFENSIBLE GOVERNANCE MODEL:
MODEL S2 — Single Researcher + Pre-execution Independent Statistical Review
```

This recommendation is conditional and not approved.

Before ADR-0005 scientific decisions can proceed to acceptance, the one real
external role required by this minimum model is:

```text
Qualified Independent Statistical Reviewer
engaged before future-data exposure
```

The reviewer must assess the complete integrated scientific contract, record
conflicts and objections, and provide approval or rejection before the
statistical contract freeze and future-data eligibility lock.

Separate external people are not inherently required for Lead Scientific
Owner, Package Owners, Custody Authority, Exposure Authority, Audit Reviewer,
or ADR Acceptance Authority if approved immutable and automated controls make
their critical assertions independently verifiable.

However, if the project cannot establish tamper-evident custody, effective
quarantine, result suppression, immutable access evidence, and sealed
execution without relying solely on the researcher's unverifiable assertion,
Model S2 is insufficient and Model S3 becomes the minimum defensible model.

External review performed only after execution does not satisfy the required
pre-exposure statistical review.

## Final state

```text
D01:                         NOT APPROVED
D32:                         NOT APPROVED
D33:                         NOT APPROVED
Authority assigned:          NO
Governance model approved:   NO
Scientific decisions:        NONE
Implementation gate:         CLOSED
```
