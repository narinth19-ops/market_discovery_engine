# Feature State Recovery Review

## Persisted historical state

The content-identified S03
`focused_candidate_discovery_walk_forward.csv` stores, per candidate and test
year:

- training start/end year;
- `q1_atr`, `q2_atr`;
- `q1_range_compression`, `q2_range_compression`;
- `q1_parkinson_volatility`, `q2_parkinson_volatility`.

The Generation 2 authoritative source contract binds S03 by SHA-256
`23e527804dd51087d69e7b99fa24c075b444eb698ef88982fab32272f451fbad` and
requires finite boundary fields. These bytes provide exact historical fitted
state for the three expanding regime dimensions.

## State classification

| dimension | result | comment |
|---|---|---|
| ATR regime | EXACT_STATE_FOUND | annual q1/q2 and training years persisted |
| range-compression regime | EXACT_STATE_FOUND | annual q1/q2 and training years persisted |
| Parkinson regime | EXACT_STATE_FOUND | annual q1/q2 and training years persisted |
| breakout bucket | NOT_APPLICABLE | fixed cuts, no fit |
| PDH bucket | NOT_APPLICABLE | fixed cuts, no fit |
| PDL bucket | NOT_APPLICABLE | fixed cuts, no fit |
| session | NOT_APPLICABLE | fixed calendar intervals |
| weekday | NOT_APPLICABLE | fixed calendar derivation |

Exact fitted state recovered: **3/3 fitted dimensions**.

Algorithm-only fitted state: **0/3**.

State not recoverable: **0/3**.

## Authority limitation

State recovery proves historical reproducibility. It does not decide whether
future observations should use the last historical boundaries, continuously
expanding boundaries, a separately frozen pre-confirmation state, or another
prospectively approved rule. Reusing historical state and refitting on eligible
future inputs have different scientific meanings and identities.

Algorithm identity and fitted-state identity must be separate whenever the
algorithm can produce different categories under different state.
