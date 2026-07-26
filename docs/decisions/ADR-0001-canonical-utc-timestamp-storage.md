# ADR-0001: Canonical UTC Timestamp Storage

- Status: Accepted
- Date: 2026-07-26
- Decision Owners: UNKNOWN FROM REPOSITORY EVIDENCE
- Supersedes: None
- Superseded By: None

## Context

The market-data contract requires UTC timestamps. Application inputs may carry
timezone-aware `datetime` values, while the DuckDB schema stores market
timestamps in timezone-naive `TIMESTAMP` columns.

Passing a timezone-aware instant directly to a timezone-naive DuckDB column
allows DuckDB to convert the value through its session timezone before
discarding timezone metadata. The same UTC instant can therefore produce
different stored wall-clock values under UTC and non-UTC sessions.

This behavior was observed for:

- `price_bar.timestamp`;
- `dataset.first_bar`;
- `dataset.last_bar`.

The annual observation pipeline is separate from the DuckDB price-bar path.
Its DataFrames and Parquet caches currently use timezone-naive timestamps.
This decision does not change or reinterpret those artifacts.

## Decision

Application-supplied market-data timestamps represent UTC instants.

When such timestamps are written to timezone-naive DuckDB `TIMESTAMP` columns
covered by this decision:

1. timezone-aware values MUST be converted to UTC;
2. timezone metadata MUST then be removed;
3. the stored value MUST contain the corresponding timezone-naive UTC
   wall-clock fields;
4. already timezone-naive values MUST be treated as already canonical UTC and
   remain unchanged for backward compatibility.

Canonicalization MUST occur exactly once at the DuckDB insertion boundary.
DuckDB session timezone and host timezone MUST NOT change the persisted value.
Repository readers and downstream layers MUST NOT compensate for incorrectly
stored local-time values.

The covered columns remain DuckDB `TIMESTAMP`:

- `price_bar.timestamp`;
- `dataset.first_bar`;
- `dataset.last_bar`.

A migration to `TIMESTAMPTZ` or another persistent representation requires a
later accepted ADR that supersedes this decision.

This decision does not establish a representation policy for database-generated
audit timestamps, research-run timestamps, observation caches, or historical
row repair.

## Rationale

The selected representation preserves the existing schema and repository APIs
while making storage deterministic across development and EC2 environments.
It restores the documented UTC meaning without expanding the change into
Parquet migration, cache regeneration, or research-artifact reproduction.

Canonicalization at the insertion boundary provides one ownership point.
Readers receive stable UTC wall-clock values and do not need to know the
writer's host or DuckDB session timezone.

Treating timezone-naive inputs as already canonical UTC preserves compatibility
with existing callers. Such inputs carry no offset evidence, so the repository
cannot safely infer or convert an alternative timezone.

This decision follows the constitutional priorities of mathematical
correctness, reproducibility, data integrity, architectural consistency, and
incremental complexity.

## Invariants

- The same UTC instant MUST produce the same stored value under every host and
  DuckDB session timezone.
- A timezone-aware value MUST be converted to UTC before timezone metadata is
  removed.
- Covered stored values MUST be timezone-naive UTC wall-clock values.
- A timezone-naive input MUST remain unchanged and is assumed to represent UTC.
- Canonicalization MUST occur before DuckDB performs type coercion.
- Repository readers MUST return stored values without local-time adjustment.
- Query filters MUST operate against canonical stored values rather than
  compensating for insertion errors.
- Downstream research layers MUST NOT apply corrective timezone shifts to
  DuckDB values.
- Changing the DuckDB session timezone MUST NOT change persisted covered
  timestamps.
- The existing observation and annual Parquet representations MUST NOT be
  silently reclassified by this decision.
- Historical-row repair MUST remain separate from the active write contract.

## Alternatives Considered

### Migrate DuckDB Columns to `TIMESTAMPTZ`

Rejected for the current architecture. It would require schema migration,
historical-row interpretation, repository output changes, query compatibility
review, and broader downstream validation.

### Preserve Local Wall-clock Time

Rejected because persisted values would depend on the writer's environment and
would violate the UTC-only market-data contract.

### Compensate in Repository Readers

Rejected because it leaves inconsistent data in storage, duplicates conversion
logic, and requires every reader to reproduce the same correction.

### Convert the Full Downstream Pipeline to Timezone-aware Timestamps

Rejected because it would change observation and Parquet representations,
require cache regeneration, and risk changing calendar-derived research
properties and historical artifacts.

### Rely on DuckDB Session Timezone

Rejected because correctness would depend on mutable connection state. One
unconfigured connection could silently reintroduce environment-dependent
storage.

## Consequences

### Positive

- Covered market timestamps are deterministic across UTC and non-UTC sessions.
- Existing DuckDB schemas and repository APIs remain compatible.
- Price-bar and dataset-catalog boundaries use the same UTC meaning.
- Observation caches, statistical methods, and research artifacts are
  unchanged.
- Future covered writers have a single insertion-boundary rule.

### Negative

- DuckDB values do not retain timezone metadata.
- Timezone-naive values rely on the documented UTC convention.
- Existing callers can still supply ambiguous timezone-naive values.
- Previously shifted database rows are not repaired automatically.

### Risks

- Direct SQL import paths may bypass the canonical insertion boundary.
- Future writers may incorrectly declare compliance without non-UTC-session
  validation.
- Historical shifted rows may be mistaken for canonical rows if they are not
  audited before repair.

## Validation

The active implementation is validated by tests that:

- write the same aware `MarketBar` timestamp under UTC and Asia/Bangkok DuckDB
  sessions and assert the same naive UTC value;
- verify repository date filtering against canonical stored values;
- write dataset catalog boundaries under Asia/Bangkok and assert naive UTC
  `first_bar` and `last_bar`;
- verify `list_datasets()` and `dataset_summary()` return consistent
  boundaries.

The relevant implementation was established by commits:

- `e74c346` (`fix(database): enforce canonical UTC timestamp storage`);
- `8440b56` (`fix(database): canonicalize dataset catalog timestamps`).

## Implementation Impact

The current implementation uses
`src.database.timestamp.canonicalize_utc_for_duckdb` at the covered insertion
boundaries. The helper name and internal mechanics are implementation details;
future implementations MAY change them while preserving this ADR's invariants.

Currently verified call paths are:

- `DuckDBHistoricalBarWriter` for `price_bar.timestamp`;
- `insert_price_bars()` for DataFrame-based `price_bar.timestamp`;
- `update_dataset_catalog()` for `dataset.first_bar` and
  `dataset.last_bar`.

The following boundaries are not declared compliant by this ADR and require
separate review:

- `src/importers/import_twelvedata.py`;
- `src/pipeline/import_histdata_m1_to_h1.py`;
- freshness-analysis reference-time normalization;
- `price_bar.ingested_at`;
- `dataset.created_at`;
- `research_run.started_at` and `research_run.finished_at`;
- annual HistData research loading;
- observation DataFrames and annual Parquet caches.

## Historical Data and Migration Policy

This ADR defines the active architecture contract for covered writes. It does
not prove that existing database rows were written under UTC sessions or
contain canonical values.

No automatic migration or repair is authorized by this decision. Historical
row detection, classification, backup, correction, and validation require a
separate audited feature. A repair process MUST distinguish already canonical
rows from shifted rows before mutation.

## Documentation Impact

- `docs/data_contract.md` defines the active market timestamp semantics.
- `docs/spec/06_DATA_MODEL.md` distinguishes DuckDB storage from observation
  and Parquet representations.
- `docs/spec/10_DECISIONS.md` registers this accepted ADR.
