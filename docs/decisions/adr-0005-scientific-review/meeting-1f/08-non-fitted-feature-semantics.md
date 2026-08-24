# Non-Fitted Feature Semantics

Prospective confirmation preserves the established historical F1/F2 rules
without new fitting:

- `breakout_strength_bucket`: historical fixed intervals at 0, 0.25, 0.50,
  and 1.00 over the historical breakout-strength quantity;
- `pdh_distance_bucket` and `pdl_distance_bucket`: fixed cuts at -0.5 and 0.5,
  using previous UTC daily high/low and historical ATR normalization;
- `session`: historical UTC hour partitions and frozen label aliases;
- `weekday`: canonical UTC timestamp day with frozen English vocabulary.

These are **F3_SEMANTICS_SELECTED_PENDING_FAILURE_POLICY**. No refitting,
contemporary renormalization, or alternative session convention is introduced.

Remaining decisions are rolling warm-up, null/non-finite arithmetic, missing
prior level/column, out-of-domain value, duplicate timestamp, locale/library
stability, unknown category, and candidate/month/run failure consequences.
