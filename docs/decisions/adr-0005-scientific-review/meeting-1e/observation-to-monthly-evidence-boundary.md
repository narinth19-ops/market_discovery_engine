# Observation-to-Monthly Evidence Boundary

## D03b output

One immutable observation outcome record should eventually distinguish:

- candidate identity and D03a selection lineage;
- observation identity;
- canonical UTC event/start timestamp;
- outcome endpoint or realized horizon;
- configured outcome horizon and outcome-contract identity;
- numerical value when valid;
- validity state;
- source-price/data identity and provenance;
- direction authority/composition identity when applicable; and
- deterministic numeric-representation metadata required by D07.

This is a required information inventory, not an approved carrier design.

## D05 input

D05 receives an ordered collection of valid observation-level records for one
candidate-month plus explicit unavailable/invalid evidence needed by D17/D25.
D05, not D03b, decides mean, median, winsorization, weighting, monthly
normalization, observation-count weighting, and support interaction.

## State preparation

- `VALID_NUMERIC_OUTCOME`: finite value produced under the frozen contract;
- `ZERO_NUMERIC_OUTCOME`: valid numerical zero, distinct from missingness;
- `UNAVAILABLE_OUTCOME`: required future data/path endpoint not available;
- `INVALID_OUTCOME`: contract/provenance/numeric rule violated.

These state names are **PROPOSED_FOR_DECISION**, not approved. D03b owns the
meaning of production/validation states; D17 owns missingness consequences;
D25 owns invalidation scope; support policy owns whether a month is supported.
No unavailable or invalid state may be silently encoded as numeric zero.

Monthly aggregation boundary: **DEFINED, AGGREGATOR UNSELECTED**.
