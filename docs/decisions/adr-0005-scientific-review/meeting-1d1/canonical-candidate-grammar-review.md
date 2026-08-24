# Canonical Candidate Grammar Review

Classification: **HISTORICALLY_PROVEN** as descriptive historical grammar;
normative confirmation use is pending governance.

## Grammar

```text
candidate  := predicate ("__" predicate)+
predicate  := key "=" value
```

For the historical parser:

- component delimiter: literal `__`;
- key/value separator: the first literal `=`;
- key and value must be non-empty after trimming;
- duplicate keys are rejected;
- canonical output orders keys lexicographically;
- canonical values are string-rendered tokens;
- canonical historical identifiers use no whitespace normalization in the
  authoritative CandidateID schema;
- no escaping rule is defined for embedded `__` or `=` beyond first-`=` split;
- canonical verification requires parse-and-render equality;
- current code uses Python Unicode strings and UTF-8 for later canonical hash
  serialization.

The Generation 2 authoritative source contract independently defines
`CandidateID` as a nonempty canonical predicate conjunction with unique,
lexically ordered keys and no whitespace normalization. Historical artifacts
and parser/canonicalizer behavior agree for all 374 names.

## Allowed keys and values

The closed historical 374 inventory contains only the eight dimensions and
value domains listed in `predicate-semantic-inventory.md`. A confirmation
grammar must reject unknown keys and out-of-domain values rather than inherit
the generic parser's permissiveness.

## Sufficiency decision

For reconstructing the exact predicate token set, the name is:

**B — SUFFICIENT WITH VERSIONED PARSER AUTHORITY**.

The future authority must freeze delimiter/separator behavior, UTF-8 encoding,
closed key/value vocabulary, duplicate/unknown handling, lexical ordering, and
parse/render equality.

For reconstructing actual row membership, the name is insufficient because it
does not encode feature producers, boundaries, normalization, dtype, or null
semantics. Descriptive grammar must not be silently promoted to full D03a
authority.
