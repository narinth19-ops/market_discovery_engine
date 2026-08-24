# Source and Numeric Authority Boundary

## Source-price requirements

A later source authority must bind:

- instrument exactly XAUUSD;
- canonical UTC timestamp semantics and observation ordering;
- price fields and their market meaning;
- vendor/source provenance without choosing a vendor here;
- dataset identity, eligibility, quarantine, and custody;
- adjustment and revision policy;
- deterministic lookup and duplicate-timestamp rule;
- missing start/end/path behavior; and
- market-gap and closure behavior.

D03b owns the scientific price functional. D19 owns revision policy and D32
owns future-data custody/release. Those authorities supply identified data but
must not reinterpret D03b.

## Mathematical value versus encoding

D03b must specify the mathematical domain and facts that D07 preserves:

- finite versus unavailable/invalid;
- sign and exact zero;
- bounds where intrinsic (for example barrier payoff);
- ordering where used;
- equality at scientific decision boundaries;
- precision requirements sufficient to reproduce the formula; and
- deterministic arithmetic provenance.

D07 must later freeze canonical encoding, serialization, rounding if any,
non-finite rejection, and reproducible computation. Binary float is a recovered
historical representation, not automatic confirmation authority.

Source-price authority: **REQUIREMENTS DEFINED; SOURCE NOT SELECTED**.
Numeric boundary: **MATHEMATICAL FACTS SEPARATED FROM OPEN D07 ENCODING**.
