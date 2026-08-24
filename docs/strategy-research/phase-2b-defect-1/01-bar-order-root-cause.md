# Phase 2B-D1 Bar-Order Root Cause

Status: `ROOT CAUSE CONFIRMED`

## Primary classification

`C — DUPLICATE TIMESTAMP ROWS`

The annual raw XAUUSD M1 files for 2019 through 2025 each contain one
repeated 60-minute block during the late-October clock transition. Each block
contains 60 duplicated timestamps and 120 rows. The second copy begins after
the first copy ends, creating one adjacent timestamp inversion per affected
partition.

All duplicate pairs have identical OHLC values. No conflicting raw duplicate
was found. There is no overlap or inversion between adjacent annual
partitions.

The failed runner selected raw rows by required timestamp but retained both
physical copies. Edge 8 was the first selected bar subset to include an
affected repeated-hour timestamp, so its evaluator input was not strictly
increasing. This is a raw-bar assembly defect, not an observation, event join,
timezone-normalization, or strategy-semantics defect.

## Existing canonical authority

- `pipeline.canonicalizer` establishes chronological timestamp ordering.
- `pipeline.validator` treats duplicate timestamps as invalid canonical data.
- `HistDataMonthlyMerger` collapses only byte-identical duplicate timestamp
  rows and rejects conflicting duplicates.
- `FixedHypothesisBacktestEvaluator` requires globally strictly increasing
  canonical bar timestamps.

Together these authorities permit deterministic chronological assembly and
collapse of exact duplicate bars. They do not authorize selecting among
conflicting OHLC records.

## Dataset integrity summary

- Raw partitions checked: 12/12.
- Observation partitions checked: 12/12.
- Raw internally strict and unique: 5/12 (2015–2018 and 2026).
- Raw affected: 7/12 (2019–2025), 60 duplicate timestamps per partition.
- Raw conflicting duplicates: 0.
- Raw cross-partition overlaps/inversions: 0.
- Observation internally strict and unique: 12/12.
- Observation cross-partition overlaps/inversions: 0.

### Raw partitions

| Year | Rows | First timestamp | Last timestamp | Internally strict | Duplicate timestamps | Conflicts |
|---:|---:|---|---|---|---:|---:|
| 2015 | 351666 | 2015-01-01 18:01 | 2015-12-31 16:58 | yes | 0 | 0 |
| 2016 | 353415 | 2016-01-03 18:01 | 2016-12-30 16:48 | yes | 0 | 0 |
| 2017 | 352360 | 2017-01-02 18:01 | 2017-12-29 16:58 | yes | 0 | 0 |
| 2018 | 353778 | 2018-01-01 18:01 | 2018-12-31 16:58 | yes | 0 | 0 |
| 2019 | 352688 | 2019-01-01 18:00 | 2019-12-31 16:58 | no | 60 | 0 |
| 2020 | 354351 | 2020-01-01 18:00 | 2020-12-31 16:58 | no | 60 | 0 |
| 2021 | 353446 | 2021-01-03 18:00 | 2021-12-31 16:58 | no | 60 | 0 |
| 2022 | 354628 | 2022-01-02 18:00 | 2022-12-30 16:57 | no | 60 | 0 |
| 2023 | 308812 | 2023-01-02 18:00 | 2023-12-29 16:57 | no | 60 | 0 |
| 2024 | 355652 | 2024-01-01 18:00 | 2024-12-31 16:57 | no | 60 | 0 |
| 2025 | 354011 | 2025-01-01 18:00 | 2025-12-31 16:57 | no | 60 | 0 |
| 2026 | 171647 | 2026-01-01 18:00 | 2026-06-26 16:58 | yes | 0 | 0 |

The affected duplicate intervals are 19:00 through 19:59 on 2019-10-27,
2020-10-25, 2021-10-31, 2022-10-30, 2023-10-29, 2024-10-27, and
2025-10-26. All 11 adjacent year boundaries have zero overlap and zero
inversion.

### Observation partitions

| Year | Rows | First timestamp | Last timestamp | Internally strict | Duplicate timestamps |
|---:|---:|---|---|---|---:|
| 2015 | 90345 | 2015-01-01 18:14 | 2015-12-31 16:55 | yes | 0 |
| 2016 | 88461 | 2016-01-03 18:29 | 2016-12-30 16:48 | yes | 0 |
| 2017 | 80772 | 2017-01-02 18:17 | 2017-12-29 16:58 | yes | 0 |
| 2018 | 88755 | 2018-01-01 18:14 | 2018-12-31 16:55 | yes | 0 |
| 2019 | 89266 | 2019-01-01 18:18 | 2019-12-31 16:51 | yes | 0 |
| 2020 | 90839 | 2020-01-01 18:16 | 2020-12-31 16:55 | yes | 0 |
| 2021 | 91000 | 2021-01-03 18:17 | 2021-12-31 16:58 | yes | 0 |
| 2022 | 90546 | 2022-01-02 18:28 | 2022-12-30 16:48 | yes | 0 |
| 2023 | 81820 | 2023-01-02 18:19 | 2023-12-29 16:56 | yes | 0 |
| 2024 | 94168 | 2024-01-01 18:24 | 2024-12-31 16:53 | yes | 0 |
| 2025 | 92265 | 2025-01-01 18:15 | 2025-12-31 16:57 | yes | 0 |
| 2026 | 44245 | 2026-01-01 18:16 | 2026-06-26 16:57 | yes | 0 |

All 11 adjacent observation-year boundaries have zero overlap and zero
inversion.

No partial outcome artifact was opened to reach this diagnosis.
