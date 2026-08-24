# Normative estimand

For frozen candidate `c`:

- `d_c in {-1,+1}` is its immutable D04 direction;
- `P_i^0` is the authoritative close at eligible observation row `i`;
- `P_i^10` is the authoritative close at the tenth subsequent canonical source
  bar;
- `y_(c,i) = (P_i^10 - P_i^0) / P_i^0`;
- `z_(c,i) = d_c * y_(c,i)`;
- `I_(c,m)` is the set of finite, valid, supported eligible observations for
  candidate `c` assigned to calendar month `m` by the frozen UTC month rule;
- `M_(c,m) = |I_(c,m)|^(-1) * sum_(i in I_(c,m)) z_(c,i)`;
- `S_c` is the set of months admitted by the separately frozen support rule.

The candidate estimand is

```text
theta_c = E_m[M_(c,m) | m belongs to the frozen supported-month population S_c]
```

For a finite confirmation evaluation, the descriptive estimator corresponding
to this estimand is the equal-month arithmetic average

```text
(1 / |S_c|) * sum_(m in S_c) M_(c,m).
```

This formula does not select the later inferential estimator, test statistic or
p-value method.

## Interpretation

`theta_c` is the mean direction-aligned ten-bar simple return of a typical
supported calendar month, where observations have equal weight within their
month and supported months have equal population weight. It is not the pooled
mean of all observations: high-occurrence months do not receive greater
across-month weight.

If `|I_(c,m)|=0`, the month has no monthly outcome. It is unavailable and is not
encoded as zero. D15–D18 later determine support, sufficiency and missingness
admission without changing this estimand silently.

## Hypotheses

```text
H0,c: theta_c <= 0
H1,c: theta_c > 0
```

The later inference contract must test these hypotheses for this exact
supported-month estimand.
