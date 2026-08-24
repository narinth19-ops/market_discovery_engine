# Meeting 1H summary

Meeting 1H selects `MIN_R4A_FITTING_POPULATION = 2` for all three fitted regime
features. Zero observations provide no quantiles. One observation necessarily
produces equal tertile boundaries. With two distinct finite values, the selected
interpolation yields two strictly ordered thresholds and makes low, medium and
high classification regions possible.

For every `n >= 2`, availability additionally requires finite strictly ordered
boundaries. Equal boundaries are a legitimate `UNAVAILABLE` state, distinct
from invalid provenance or numeric integrity. INIT-D applies the same rule at
confirmation start and during causal expansion.

The threshold defines when the transformation can classify; it makes no claim
about estimator stability, statistical power or evidence sufficiency. D03a is
therefore `D03A_SCIENTIFICALLY_COMPLETE_DEPENDENT_POLICIES_OPEN`. No selected
Meeting 1F/1F.1 or Meeting 1G fact is reopened, and implementation remains
prohibited.
