# Direction Coupling Analysis

Direction enters exactly once for a direction-aligned claim.

| Architecture | Location of `d_c` | Viable pairs | Required constraint |
|---|---|---|---|
| DIR-A | nowhere in `y_ci` or `theta_c` | M1/M4 only when claim is explicitly unsigned | Must not be described as directional confirmation |
| DIR-B | `y_ci = d_c * base_i` | M2 and direction-composed M4; intrinsic path direction for M3 | D03b references D04 identity; D02 must not apply direction again |
| DIR-C | raw `y_ci`; D02 defines a direction-aligned population functional | raw M1/M4 paired with directional D02 | D02 references D04 and owns composition; D03b remains unsigned |

M3 direction affects barrier construction, so multiplying its payoff by `d_c`
again is double application and scientifically incoherent. DIR-A with CLAIM-B
is also incoherent. Future outcome-dependent direction is prohibited.

D04 remains unapproved. A joint package comparing unsigned and directional
claims must include D04 because otherwise the directional alternatives are not
identifiable and the meaning of ADR-0004 direction preservation is unresolved.
