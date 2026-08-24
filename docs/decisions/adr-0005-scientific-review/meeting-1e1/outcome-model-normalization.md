# D03b Outcome Model Normalization

Status: **DECISION PACKET — NO MODEL SELECTED**

Meeting 1E listed five conceptual options. They mixed scientific objects with
cross-cutting architecture. This packet normalizes them into four model
families.

## Final model families

| Model | Scientific object | Continuity class |
|---|---|---|
| M1 — unsigned fixed-horizon price return | future price movement after an eligible occurrence, without candidate direction | GENERATION_1_SEMANTIC_CONTINUITY_PARTIAL |
| M2 — direction-aligned fixed-horizon price return | future price movement in frozen candidate direction | GENERATION_1_SEMANTIC_CONTINUITY_PARTIAL |
| M3 — directional ATR barrier payoff | outcome of a fully frozen directional TP/SL/timeout path functional | GENERATION_1_SEMANTIC_CONTINUITY_STRONG only if exact provenance is proved; otherwise PARTIAL |
| M4 — normalized or relative return | future movement relative to a frozen or causal normalization/benchmark state | NEW_CONFIRMATION_SCIENTIFIC_TARGET unless historical authority is proved |

## Mapping from Meeting 1E

- O-A is not a standalone equation. It is a continuity requirement applicable
  to M1–M3 if exact historical provenance is available.
- O-B becomes M1.
- O-C is a direction architecture and yields M2 when applied to price return;
  it is intrinsic to M3.
- O-D becomes M4 when normalization changes the measured unit; pure canonical
  encoding remains D07 rather than a scientific model.
- O-E is not a bounded model. A dedicated contract must instantiate one of the
  four mathematical families or define another complete object before review.

No option is rejected as mathematically incoherent. The unbounded O-E label is
removed from the final comparison because it is not itself a specification.
No model may be eliminated using observed performance, power, support,
implementation convenience, or publication preference.

Initial plausible options: **5**. Final scientifically distinct model families:
**4**. Models rejected as incoherent: **0**.
