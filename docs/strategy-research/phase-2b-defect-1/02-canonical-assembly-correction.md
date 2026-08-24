# Phase 2B-D1 Canonical Assembly Correction Contract

Status: `FROZEN BEFORE GREEN`

The permitted correction is limited to the raw-bar assembly boundary:

1. Accept only exact canonical bar carriers bound to immutable source
   partition identities.
2. Make caller partition ordering irrelevant by assembling all bars in
   ascending canonical timestamp order.
3. Collapse bars sharing a timestamp only when their OHLC values are exactly
   equal.
4. Reject conflicting same-timestamp bars before strategy execution.
5. Reject missing, malformed, or duplicate source-partition lineage.
6. Preserve the complete canonical partition lineage plus input, output, and
   exact-duplicate row accounting.
7. Verify that assembled timestamps are globally strictly increasing.
8. Produce identical output and accounting under deterministic replay and any
   permutation of the same partition carriers.

This correction does not alter predicates, direction, entry, TP, SL, ATR,
timeout, overlap, collision, gap, metric, or cost semantics. It does not
modify the bound source files. It does not authorize resolution of conflicting
duplicates.
