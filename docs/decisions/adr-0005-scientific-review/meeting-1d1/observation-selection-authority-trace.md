# Observation-Selection Authority Trace

## Historical path

```text
S04 canonical candidate name
    -> FocusedCandidateManifestLoader
    -> CandidateParser
    -> Candidate(name, filters)
    -> StreamingCandidateValidationRunner
    -> IncrementalWalkForward.transform_and_update_year
    -> WalkForwardCandidateFilter.apply
    -> AND of normalized exact-equality predicates
    -> selected historical rows
```

The S04 provenance binds workflow `candidate_statistical_validation` version 1,
git commit `c9f05824b7299c27d27ec0d3d649e37f9a8ae8d9`, observation-column inventory,
and annual observation partition hashes.

## Reconstructable historical rule

For an already transformed row, the recorded rule is:

```text
selected(c, x) = all(
    x[key] == normalize(key, value)
    for (key, value) in parse(canonical_name(c))
)
```

The explicit historical aliases are session title-case to lowercase labels and
ATR `high` to `high_atr` for the frozen cohort. Predicate order is not
scientifically material under conjunction.

## Hidden semantics and materiality

| hidden fact | can alter selected rows? | status |
|---|---|---|
| feature/bucket producer version | yes | SCIENTIFICALLY_MATERIAL_BLOCKER |
| walk-forward training-state timing | yes | SCIENTIFICALLY_MATERIAL_BLOCKER |
| quantile algorithm and boundary inclusion | yes | SCIENTIFICALLY_MATERIAL_BLOCKER |
| session hour boundaries/timezone | yes | SCIENTIFICALLY_MATERIAL_BLOCKER |
| alias normalization | yes | SCIENTIFICALLY_MATERIAL_BLOCKER |
| pandas dtype/coercion/null behavior | yes | SCIENTIFICALLY_MATERIAL_BLOCKER |
| unknown categories | yes | SCIENTIFICALLY_MATERIAL_BLOCKER |
| absent columns | changes evaluability/failure | SCIENTIFICALLY_MATERIAL_BLOCKER |
| predicate iteration order | no under pure AND | NON_MATERIAL except identity serialization |
| DataFrame copy/index-name mechanics | no | IMPLEMENTATION_DETAIL |

Direction, signal name, outcome horizon, and outcome transformation are not
part of the traced selection predicate. They belong downstream of D03a.

## Authority conclusion

Historical row selection is replayable where the exact code and frozen inputs
remain available. A prospective confirmation implementation using only the
same canonical name could select different rows because the name does not bind
the upstream feature and comparison contract. Historical replayability is not
yet normative D03a authority.
