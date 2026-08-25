# Generation-2B Corrected Execution Record

Status: `EXECUTED — POST-EXECUTION VERIFIED`

## Repository authority

Execution code checkpoint:

    962fd29652ee7eb7a741d57381a8d2fb058b41e5

## Execution authority

Generation-2B corrected execution manifest:

    sha256:d9b48ce549102049cace185852ae1a926c0eb604b92d40854bdb76c9888a3cfc

Generation-2A normalized result:

    sha256:6f3fe56780e5b203bf7bc7034561859d961bede85a342ce871b38a6cbf4517e9

Corrected Phase-2B batch result:

    sha256:c4f72c963e320bc6a5e4c0c910519d53af61667a315705fe19019ed700fb8ed0

Target risk fraction:

    0.001

## Materialized result

Artifact path:

    results/strategy_research/generation_2b/corrected_execution_result.json

Semantic execution-result identity:

    sha256:4afa59595084a5cf4065dcb38e4216fbd5916cb507a52ec3186bae403dad7393

Artifact byte identity:

    sha256:2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f

Artifact bytes:

    9223

## Family verification

Strategy count:

    9

Reconciliation count:

    9

Reconciled:

    9 / 9

Classification inventory:

    N1 = 6
    N2 = 1
    N3 = 2
    N4 = 0
    N5 = 0

Classification by strategy:

    STRAT_G1_0001_V1 = N1
    STRAT_G1_0013_V1 = N2
    STRAT_G1_0002_V1 = N1
    STRAT_G1_0016_V1 = N1
    STRAT_G1_0019_V1 = N1
    STRAT_G1_0024_V1 = N1
    STRAT_G1_0027_V1 = N3
    STRAT_G1_0023_V1 = N3
    STRAT_G1_0022_V1 = N1

## Post-execution verification

Verified after execution:

- semantic execution-result identity recomputed exactly;
- execution-manifest authority matched;
- corrected Phase-2B batch authority matched;
- target-risk fraction remained `0.001`;
- exact nine-strategy family and order were preserved;
- all nine Generation-2A reconciliation checks passed;
- every Generation-2B cumulative sized result reconciled exactly to
  `Generation-2A normalized cumulative * 0.001`;
- no Generation-1, Generation-2A, or corrected Phase-2B artifact was rewritten.

## Scientific interpretation

Generation-2B is a risk-normalized sizing translation of the previously
authorized Generation-2A normalized-return evidence.

The execution does not constitute new independent market evidence.

The result preserves the frozen normalized robustness classification under the
authorized positive scalar sizing transformation.

This record freezes the successfully executed corrected Generation-2B result.
