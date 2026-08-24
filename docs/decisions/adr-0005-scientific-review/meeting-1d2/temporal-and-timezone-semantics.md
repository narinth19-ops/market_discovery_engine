# Temporal and Timezone Semantics

## Walk-forward state

Generation 1 validation used expanding past-only state. For a test year, regime
boundaries were fitted from observations accumulated in earlier years, applied
to the test-year rows, and updated afterward. No future test-year values entered
that year's thresholds.

Historical classification: **PROSPECTIVELY_WELL_DEFINED AS AN ALGORITHM**, but
**HISTORICALLY_DEFINED_BUT_CONFIRMATION_RULE_MISSING** as authority. It is not
yet decided whether future confirmation restarts, continues, or freezes the
historical state.

## Timestamp authority

ADR-0001 establishes canonical timezone-naive UTC storage and prohibits
downstream corrective shifts. Thus the timestamp timezone is
**EXPLICITLY_FROZEN** at the storage boundary.

The traced validation preparation derives:

- weekday from the canonical UTC timestamp;
- session `[00:00,08:00)→asia`, `[08:00,13:00)→london`,
  `[13:00,22:00)→new_york`, otherwise `other`.

There is no daylight-saving adjustment. Midnight belongs to Asia; boundary
hours belong to the later interval. Invalid timestamps fail during parsing or
produce unavailable calendar values depending on input path.

Other repository scripts contain different session ranges. Therefore the
historical session rule is reconstructable through S04 provenance, while its
prospective confirmation adoption remains a scientific decision. Host timezone
must not participate.

`hour_bucket` is not part of the frozen eight and is not reviewed as candidate
semantics here.
