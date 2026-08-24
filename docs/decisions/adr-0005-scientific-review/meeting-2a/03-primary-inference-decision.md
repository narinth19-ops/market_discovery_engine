# Primary inference decision

Decision: **PRIMARY METHOD NOT SELECTED**

The current authority is insufficient to choose a candidate-level method that
both targets the selected equal-month mean and yields defensible one-sided
p-values for Holm.

The obstruction is mathematical, not procedural:

- arbitrary within-month dependence is handled by using one monthly unit;
- across-month independence, normality, symmetry and exchangeability are not
  justified;
- a weak-dependence/moment envelope has not been selected;
- D14 does not yet fix the number of collected calendar months;
- D15 does not yet fix the minimum number of supported months; and
- simple returns have no frozen upper bound enabling a distribution-free mean
  concentration test.

Consequently:

- **D09:** `BLOCKED_BY_D10_D14_D15`;
- **D10:** `DEPENDENCE_STRUCTURE_SELECTED_ENVELOPE_OPEN`;
- **D11:** `BLOCKED_BY_D09_D10`;
- **D12:** `NOT_APPLICABLE_PENDING_METHOD_SELECTION`;
- **D13:** `NOT_APPLICABLE_PENDING_METHOD_SELECTION`.

The next adjudication must jointly freeze D14, D15 and a scientifically
defensible across-month dependence/moment envelope, then compare the remaining
HAC, block-bootstrap and self-normalized candidates. It must not choose their
parameters from future candidate outcomes.

A constant p-value of one remains the fail-closed representation for a
non-evaluable hypothesis at the later family boundary; it is not a primary
inference method and supplies no favorable evidence.
