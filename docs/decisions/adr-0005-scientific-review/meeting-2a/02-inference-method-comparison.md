# Candidate-level inference method comparison

All methods target `H0,c: theta_c <= 0` against `H1,c: theta_c > 0` using
monthly units. None is selected as primary at this checkpoint.

| Method | Validity and dependence | Small-sample / p-value status | Decision |
|---|---|---|---|
| IID one-sample t-test | exact only under IID normal months; usual approximation needs independence and adequate tails | unjustified with serial dependence, skewness and unknown month count | REJECT_PRIMARY; descriptive sensitivity only if preregistered |
| Studentized HAC test | asymptotic under stationarity, finite moments and weak dependence; needs frozen kernel/bandwidth | tail calibration at Holm-scale thresholds is not established for unknown fixed horizon | CANDIDATE_AFTER_D10/D14/D15/D37 |
| sign test | distribution-free for sign probability/median-like target, not the selected mean | changes the null unless extra structure is imposed | REJECT_PRIMARY |
| sign-flip test | exact under joint sign invariance/symmetry; serial version needs stronger invariance | symmetry is not justified; prior implementation is not authority | REJECT_PRIMARY |
| moving/stationary block bootstrap | asymptotic under stationary weak dependence and valid block-rate conditions | needs horizon, block rule, resample policy and extreme-tail calibration | CANDIDATE_AFTER_D10/D12–D15/D37 |
| block permutation/randomization | requires block exchangeability or a randomized assignment mechanism | neither exists for ordered market months | REJECT_PRIMARY |
| concentration/bound method | finite-sample control would require defensible bounds or moment/dependence constants | simple return is not bounded above and constants are absent | INFEASIBLE_UNDER_CURRENT_TARGET |
| self-normalized time-series mean test | can avoid direct long-run-variance tuning but remains asymptotic under dependence/moment conditions | finite-horizon Holm-tail validity remains unproved | CANDIDATE_AFTER_D10/D14/D15/D37 |

For HAC, bootstrap and self-normalization, an asymptotic theorem alone does not
establish reliable super-uniform p-values at the extreme marginal tail levels
that a 374-member Holm family may reach. Outcome-independent D37 calibration is
therefore necessary but cannot rescue an invalid assumption set.

D12 and D13 are not applicable yet because no resampling architecture is
selected. They must be reopened if a bootstrap method is later selected.
