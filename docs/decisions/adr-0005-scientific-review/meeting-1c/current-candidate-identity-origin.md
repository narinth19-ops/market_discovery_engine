# Current Candidate Identity Origin

Classification: **MEMBERSHIP_IDENTITY_ONLY**

## Actual implemented identity contract

`ConfirmationCandidateManifest` requires each member to already be a string of
the form `sha256:<64 lowercase hex>`. It does not compute candidate identities.
It computes only the manifest identity from this canonical JSON preimage:

```json
{
  "contract_version": 1,
  "candidates": ["<member SHA values sorted by UTF-8 bytes>"]
}
```

The repository owner therefore verifies formatting, uniqueness, membership,
ordering independence, and manifest integrity. It does not reveal or validate
the preimage of any member SHA.

No production call site constructing a populated confirmation manifest and no
persisted 374-member confirmation manifest artifact was found in the targeted
review. Accordingly, the origin of the member SHA values is not recoverable
from the accepted confirmation boundary reviewed here.

## What the identity binds

- the exact set of supplied opaque candidate SHA values;
- the set cardinality;
- absence of duplicate member identities;
- manifest contract version 1.

## What it does not demonstrably bind

- canonical candidate predicate syntax;
- feature names or values;
- bucket/regime definitions;
- comparison, normalization, mask, or missing-value semantics;
- candidate direction;
- direction provenance;
- observation-level outcome or estimand semantics;
- historical artifact identity or run provenance.

It is unknown whether an upstream system originally hashed some of these facts;
the current repository boundary neither proves nor verifies that preimage.

## Semantic substitution risk

The SHA format prevents casual mutation of a known preimage, but opaque values
without a verified preimage contract do not prevent an authority from assigning
the same semantic label inconsistently across artifacts. Two semantically
different definitions could be represented by different opaque SHA values yet
silently substituted in a mapping; the current manifest would still be valid.
Theoretical SHA collision is not the relevant risk.

## Additive authority consequence

The proposed architecture should retain `candidate_identity` as frozen
membership and add a separately computed
`candidate_semantic_authority_identity`. A deterministic mapping artifact must
bind both identities plus the historical canonical name and provenance. This
preserves ADR-0004 membership while making predicate, direction, and later
approved semantic facts independently verifiable. It does not require changing
the current candidate or manifest identity formulas.
