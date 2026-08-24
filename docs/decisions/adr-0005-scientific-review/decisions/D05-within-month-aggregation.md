# D05 — Within-Month Aggregation

- Decision ID: D05
- Status: **SELECTED / FORMAL_APPROVAL_PENDING**
- Approval: **NONE**

The earlier independent expanded-review protocol remained `NOT_ASSIGNED` and
was superseded by the authorized Meeting 1G solo-research adjudication. No
external-review approval is implied.

D05 owns `z_cm = g(M_cm)`. Arithmetic mean, median, trimmed/robust location,
sign balance, and other functionals estimate different population quantities.
Therefore D05 is a first-class scientific decision and must be frozen jointly
with D02/D03b rather than selected as implementation detail.

At the pre-Meeting-1G checkpoint no functional, zero rule or support interaction
was selected. Implementation gate: **CLOSED**.

## Meeting 1G solo-research decision

For supported eligible observation set `I_(c,m)`, select the arithmetic mean:

```text
M_(c,m) = (1 / |I_(c,m)|) * sum_(i in I_(c,m)) z_(c,i).
```

This estimates the average direction-aligned observation outcome within a
supported month without changing the target through robustification. If the set
is empty, the monthly outcome is `UNAVAILABLE`, not zero. D16 later sets the
minimum observation threshold. Formal approval remains pending.
