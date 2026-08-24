# Scientific Remediation Options

No option is selected or approved by this review.

| option | family preservation | adaptation risk | identity continuity | ADR impact | future-data exposure | new identity | independent review |
|---|---|---|---|---|---|---|---|
| R-A recover original external artifact | exact if authentic | low | potentially restores original bridge | no amendment if authority is proven | none required | no | authenticity and full 374 verification |
| R-B additive semantic identity authority | possible only if anchored directly to frozen historical set; cannot map unknown old SHAs | medium if presented as old-SHA recovery | old SHA continuity remains absent | ADR-0004 clarification likely; ADR-0005 approval required | must precede exposure | yes, additive | mandatory |
| R-C re-materialize from frozen historical authority | yes if exact S04 set equality is enforced | low-to-medium; governance must prevent substitutions | creates transparent new continuity, not historical SHA continuity | explicit new authority event; possibly clarification | must precede exposure | yes | mandatory |
| R-D amend/clarify ADR-0004 | can declare canonical S04 names as semantic authority | low if no membership changes | clarifies that SHA-only infrastructure was never semantic authority | formal ADR-0004 amendment/clarification | none; must precede execution | likely triggers new semantic/run identities | mandatory |
| R-E new confirmation preregistration | preserves historical set if imported exactly | low if sealed before exposure | establishes a fresh, explicit chain | ADR-0005 and new preregistration authority | prohibited until freeze | yes | mandatory |
| R-F block confirmation | preserves family by non-use | none | unresolved | ADRs remain proposed/incomplete | none | no | governance records blocker |

## R-A — recover original external artifact

Advantages: strongest continuity if the original bytes, producer, identity, and
custody can be authenticated. Risks: an unreferenced file may be retrospective
or fabricated. Reject unless it has pre-existing content identity or equally
strong contemporaneous provenance, exactly 374 unique mappings, and independent
verification.

## R-B — additive semantic identity authority

Advantages: avoids rewriting the current carrier formula. Risks: without the
old SHA-to-name bridge, no additive identity can truthfully attach semantics to
a particular old SHA. It is defensible only when attached directly to the
historical canonical family and explicitly records that old member continuity
is absent. Reject if described as recovery or if it permits candidate
substitution.

## R-C — re-materialize the confirmation family

Advantages: makes preimages, semantic facts, source identities, and verification
explicit while preserving the exact 374-name set. Risks: this is a new authority
event and must not inherit a fictitious old SHA history. Reject if any candidate
is added, removed, reordered semantically, or selected using later evidence.

## R-D — ADR-0004 amendment or clarification

Advantages: aligns normative language with the evidence that actually existed
at acceptance. Risks: retrospective clarification can look like rewriting the
freeze. It requires a transparent change record explaining that membership is
unchanged and why later SHA infrastructure is non-authoritative for semantics.
Reject after future-result exposure or if it changes family membership.

## R-E — new confirmation preregistration

Advantages: creates a clean identity, custody, statistical-contract, and
execution boundary before eligible data. Risks: additional delay and the need
to prove exact import of the historical family. Reject if informed by future
confirmation outcomes or if it silently changes candidate semantics.

## R-F — block confirmation

Advantages: fully protects the independent-confirmation claim. Risk: no
confirmation execution or claim is possible. This remains mandatory whenever
identity remediation cannot be completed prospectively without selection or
semantic invention.
