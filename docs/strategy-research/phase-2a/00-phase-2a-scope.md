# Strategy Research Phase 2A scope

Status: **COMPLETE — PRE-PNL ENGINE FROZEN**

Phase 2A fixes and validates the deterministic evaluator needed for the nine
Phase 1 hypotheses. All behavioral tests use synthetic, non-result-bearing
bars and events. The evaluator has not been run against the nine historical
edge streams, and no historical strategy PnL was calculated or inspected.

The evaluator consumes canonical ordered XAUUSD one-minute bars, an already-
frozen occurrence stream, condition-bar ATR, one frozen hypothesis, and an
explicit cost configuration. It does not discover candidates, evaluate
predicates, select parameters, combine edges, or allocate capital.

Track B and D37 remain parallel and untouched.
