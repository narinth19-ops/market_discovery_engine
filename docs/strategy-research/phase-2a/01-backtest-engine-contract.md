# Backtest engine contract

Execution-contract identity:
`sha256:5416b0ad749e27cc3269a72e9ddf3265aa86be38250a5e171c9a574e900c069b`

Canonical identity preimage:

| Semantic | Frozen value |
|---|---|
| contract version | 1 |
| direction | `-1` SHORT |
| entry | `NEXT_CANONICAL_BAR_OPEN` |
| ATR authority | `CONDITION_BAR_ATR14` |
| take profit | 1.0 ATR |
| stop loss | 1.0 ATR |
| timeout | 10 bars including entry bar |
| repeated signal | ignore while pending/open |
| collision | same-bar both-hit → stop-loss first |
| gap | TP at barrier; SL at adverse open |
| gross return | `(entry-exit)/entry` |
| net accounting | gross minus additive return costs |

Any material change produces a different canonical SHA-256 identity.
Construction rejects stale identities.

## State machine

```text
FLAT -> SIGNAL_OBSERVED -> PENDING_ENTRY -> OPEN -> EXITED -> FLAT
```

A signal is observed only at a completed canonical bar. Entry requires the
immediately following one-minute bar and uses its open. Missing next-bar data
creates a visible exclusion; no synthetic price is invented. Duplicate events
while pending and later same-edge events while open are ignored and recorded.

At entry, barriers are frozen from the occurrence's finite positive
condition-bar ATR. They never trail or recompute. Each hypothesis owns an
independent virtual ledger.
