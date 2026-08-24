# Meeting 1C.1 Reconstruction Readiness

ADR-0005 status: **PROPOSED — Scientific Decisions Outstanding**

Implementation gate: **CLOSED**

| component | reconstruction result | provenance strength | remaining blocker | readiness |
|---|---|---|---|---|
| SHA_TO_CANONICAL_MAPPING | NOT_RECONSTRUCTABLE | no member producer or populated manifest | recover original preimage/producer or authoritative mapping source | NOT_RECOVERABLE |
| PREDICATE_SELECTION_SEMANTICS | PARTIALLY_RECONSTRUCTABLE | recorded validation path and commit/input provenance | upstream feature/bucket semantics, dtype/null rules, normalization authority, and SHA mapping | BLOCKED_BY_AMBIGUITY |
| DIRECTION_INVENTORY | EXACTLY_RECONSTRUCTABLE for 374 historical names | content-identified S04 plus machine-readable preregistered sign/null rule | confirmation SHA mapping and authority interpretation | READY_FOR_FORMAL_SCIENTIFIC_INTERPRETATION |
| DIRECTION_PROVENANCE | FULLY_PROVABLE | source artifact identity, rule, timing, and coverage established | decide whether ADR-0004 incorporates this T1-derived/T2-frozen direction | READY_FOR_FORMAL_SCIENTIFIC_INTERPRETATION |
| FREEZE_TIMING | PARTIALLY_PROVABLE | artifact dates, git history, and accepted ADR chronology | member SHA creation/preimage and precise incorporation event unknown | BLOCKED_BY_MISSING_EVIDENCE |
| CANDIDATE_SEMANTIC_AUTHORITY_INPUTS | incomplete | historical names/directions strong; identity boundary absent | identity recovery plus predicate ambiguity decisions | NOT_RECOVERABLE |

## Formal classifications

- `SHA_TO_CANONICAL_MAPPING`: **NOT_RECONSTRUCTABLE**
- `PREDICATE_SELECTION_SEMANTICS`: **PARTIALLY_RECONSTRUCTABLE**
- `DIRECTION_INVENTORY`: **EXACTLY_RECONSTRUCTABLE**
- `DIRECTION_PROVENANCE`: **FULLY_PROVABLE**
- `FREEZE_TIMING`: **PARTIALLY_PROVABLE**

## Counts

- confirmation identities available: 0;
- historical candidates: 374;
- exact SHA matches: 0/374;
- missing SHA mappings: 374;
- duplicate/unexpected SHA matches observed: 0/0;
- historical directions reproducible: 374/374;
- historical direction null/ambiguous cases: 0/0.

## Next path

**PATH B3 — one or more essential semantic facts cannot be reconstructed.**

Recommended next milestone:

**CANDIDATE IDENTITY RECOVERY / SCIENTIFIC REMEDIATION REVIEW**

The review should first attempt to recover an original populated confirmation
manifest, member identity producer, or external authority record. If none
exists, it must evaluate the scientific consequence without inventing a hash
preimage or silently replacing ADR-0004 membership. Direction authority must
remain pending even though its historical values are exactly reconstructable.

Authority evidence materialization currently safe: **PARTIAL**. Historical
source inventory and direction reconstruction documentation are safe; final
mapping, direction authority inventory, and normative predicate contract are
not yet safe.

Scientific decisions approved: **NONE**.

ADR-0005 status changed: **NO**.

Future confirmation outcomes accessed: **NO**.

Implementation gate: **CLOSED**.
