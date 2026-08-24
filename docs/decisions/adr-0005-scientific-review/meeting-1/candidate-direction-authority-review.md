# Candidate Direction Authority Review

- Decision: D04
- Review status: **COMPLETE**
- Direction decision approved: **NO**

## Is direction already frozen?

ADR-0004 prohibits changing candidate directions after confirmation-data
exposure and requires preservation of candidate identities and masks. However,
it also explicitly defers candidate direction and mask inventories within a
future confirmation preregistration package.

The reviewed repository does not establish an accepted canonical direction
inventory for the 374 confirmation candidate identities.

Conclusion:

```text
Direction is not already frozen by a complete confirmation authority.
```

## Current possible direction sources

### Candidate representation

Historical candidates are conjunctions of dimension/value filters. The
reviewed candidate discovery configuration contains no direction dimension.

### Signal event

`SignalEvent` carries a direction in `{-1, 0, 1}`, but the confirmation
manifest does not bind event generators or event direction to candidate
identities.

### Outcome generator

The forward-return generator computes an unaligned price return. The
triple-barrier generator has a separate `trade_direction` parameter. No
reviewed confirmation contract selects one generator or binds its direction.

### Temporal reference direction

Temporal-stability artifacts contain a descriptive `reference_direction`, but
ADR-0004 prevents temporal stability from upgrading or redefining confirmation
semantics. This field is not confirmation direction authority.

## Is direction explicit or derived?

Direction is explicit in some signal/outcome components but absent from the
confirmation candidate manifest and execution contract. Any candidate-level
direction currently inferred from historical effects would be a derived fact,
and the reviewed authority does not define one canonical derivation.

## Is a derivation deterministic?

No accepted deterministic derivation was identified. Possible derivations from
candidate names, event direction, outcome generator parameters, or historical
mean sign would not be equivalent.

Deriving direction from an observed historical effect sign would additionally
be an outcome-derived choice and must not be silently adopted.

## Could future data influence direction?

Yes, unless direction is frozen before future-data eligibility lock. Any
derivation using future effect sign, p-value, support, or ranking would violate
ADR-0004.

## Is a dedicated preregistration direction carrier required?

A dedicated carrier is one possible design, but this review does not authorize
creating it. At minimum, an accepted preregistration authority must provide a
canonical mapping for every family member:

```text
candidate_identity → candidate mask → direction/sign → outcome transformation
```

This mapping may live in an expanded statistical contract, candidate manifest,
or dedicated preregistration carrier. The canonical owner remains an OPEN
architecture decision and must avoid duplicate ownership.

## Required identity binding

The future statistical contract and confirmation run must bind, directly or by
verified derivation:

- candidate identity;
- canonical candidate filter/mask identity;
- direction/sign;
- alternative-hypothesis direction;
- observation outcome transformation identity;
- horizon or path rule where relevant;
- family identity; and
- statistical contract identity.

Changing direction, mask, outcome alignment, or transformation must change the
statistical contract identity and cannot occur after future-data exposure for
the same run.

## Authority gap

The current SHA-only confirmation manifest cannot independently verify that a
future execution uses the same candidate mask or intended direction as the
frozen Generation 1 candidate.

## D04 conclusion

```text
D04: BLOCKED_BY_AUTHORITY_GAP
```

Required next evidence is a reviewed, outcome-independent candidate-to-mask and
direction inventory created before future-data exposure. No carrier or
direction value is selected by this review.
