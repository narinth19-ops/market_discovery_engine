# Current Repository State

Evidence date: 2026-07-26

This document contains mutable observed facts. It is not repository law.

## Repository Size

- Source package directories: 35 including `src`.
- Source Python modules: 366.
- Scripts: 67 including two archived entry points.
- Test files: 479.
- Test functions found by definition scan: approximately 1,568.
- Configuration files: 3.
- Result files: 157 total, including 123 active top-level and 34 archived/
  backup files.
- Data files: 43.

## Current Research Dataset

The active long research baseline uses XAUUSD HistData minute files from 2015
through partial 2026. Twelve annual observation-cache partitions contain
approximately 1.02 million observations and 47 columns.

The 2026 observation cache ends on 2026-06-26 and is treated as partial by
policy. The boundary artifact for Parkinson volatility was fitted on
2015-2024.

## Current Research Configuration

Configured features:

- returns;
- true range;
- ATR;
- breakout strength and bucket;
- range-compression ratio;
- previous-day levels;
- Parkinson volatility.

Candidate dimensions:

- session;
- weekday;
- ATR regime;
- range-compression regime;
- Parkinson-volatility regime;
- breakout-strength bucket;
- PDH and PDL distance buckets;
- hour bucket.

Single-dimension discovery is disabled, configured depth is three, and
`atr_regime=high` is a base filter.

The main signal/outcome pipeline uses breakout events and a short-direction
triple barrier with TP=1 ATR, SL=1 ATR, and maximum holding=10 bars.

## Current Artifact Counts

- Candidate fold rows: 31,998.
- Ranked candidates: 2,909.
- Statistically assessed candidates: 2,909.
- Candidate stability rows: 2,909.
- Active validated-edge registry: 248 rows.
- Rebuilt registry artifact: 1,573 rows.
- Frozen baseline snapshot: 34 validated edges and five properties.
- Canonical pattern rows: 70.
- Canonical representative families: 42.
- Validated market properties: five.

These counts describe different stages/snapshots. No formal document currently
defines their supersession relationship.

## Frozen Baseline

`baseline_snapshot.json` records:

- dataset: XAUUSD;
- coverage: 2015-2026;
- validated edges: 34;
- market properties: five;
- quality status: accepted;
- Git commit: `ea03e51262933589dd817c01626cc835a05e5cfd`.

`baseline_edge_discovery_report.md` states Phase 1 edge discovery is complete
and describes high volatility with breakout strength as the strongest
independent contribution. Later expansion/refinement work is present.

## Database State

`database/market.duckdb` contains:

- `price_bar`: 9,668 rows;
- `dataset`: zero rows;
- `research_run`: zero rows.

Price bars are XAUUSD 1h data split between source values `twelvedata` and
`twelve_data`, covering late 2025 through July 2026. This database does not
contain the long HistData baseline.

## Documentation and Maturity

The implementation is substantially more mature than `README.md` and
`CHANGELOG.md`. No accepted ADR files were found. The baseline-freeze document
under `docs/research/` is empty.

## Known Debt and Inconsistencies

- no pinned dependency/package manifest;
- stale README and changelog;
- no accepted ADRs for major research policies;
- incomplete artifact provenance and no artifact manifest;
- overlapping generic and specialized APIs;
- empty DuckDB dataset catalog despite stored bars;
- inconsistent TwelveData source spelling;
- `mid`, `medium`, and `mid_atr` regime vocabulary;
- annual CSV timestamp parsing is timezone-naive despite UTC contract;
- active, intermediate, archived, and backup artifacts share `results/`;
- several artifacts have no current script producer;
- empty bronze/silver/gold directories;
- no evidenced CI, coverage, lint, type, release, or deployment configuration.

## Explicit Unknowns

Repository evidence does not establish:

- human ownership;
- authoritative artifact lifecycle;
- external strategy/ML consumers;
- pinned reproducibility environment;
- canonical command sequence;
- runtime, memory, or EC2 constraints;
- statistical calibration rationale;
- cache/schema migration policy;
- producers of unreferenced historical research artifacts;
- data licensing and retention policy.

## Update Rule

Update this document when observed repository state changes. Do not move
mutable counts or current research choices into constitutional documents.
