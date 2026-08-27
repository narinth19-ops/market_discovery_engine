"""M150 Generation-3 production loader-to-orchestration integration boundary.

This boundary binds the M149 frozen production input loader to the already
tested historical payload orchestration without publishing a result or
consuming the M145 one-shot execution authorization.

Importing or calling this construction boundary does not invoke the one-shot
production execution/publication boundary.
"""

from __future__ import annotations

from .generation3_m145_authorized_historical_invocation import (
    GENERATION3_POST_M144_FRESH_HISTORICAL_RUNTIME_EXECUTION_AUTHORIZATION_IDENTITY,
    build_generation3_m145_historical_result_payload,
)
from .generation3_m145_production_historical_input_loader import (
    GENERATION3_M145_AUTHORIZATION_CONSUMPTION_ALLOWED,
    GENERATION3_PRODUCTION_RUNTIME_INGRESS_INPUT_IDENTITY_FREEZE_IDENTITY,
    load_generation3_m145_production_canonical_bar_rows,
    load_generation3_m145_production_calibration_observation_rows,
    load_generation3_m145_production_observation_rows,
)
from .generation3_production_observation_regime_materialization import (
    materialize_generation3_production_observation_regimes,
)


GENERATION3_M150_EXECUTION_AUTHORIZED = False
GENERATION3_M150_RESULT_PUBLICATION_AUTHORIZED = False
GENERATION3_M150_M145_AUTHORIZATION_CONSUMPTION_ALLOWED = False


def build_generation3_m150_production_historical_result_payload(
) -> dict[str, object]:
    """Bind exact frozen production inputs to historical payload construction.

    This is an integration/construction boundary only.  It neither publishes
    the returned payload nor invokes or consumes the M145 one-shot authority.
    """
    if GENERATION3_M145_AUTHORIZATION_CONSUMPTION_ALLOWED is not False:
        raise RuntimeError(
            "Generation-3 M150 loader unexpectedly permits M145 consumption"
        )

    calibration_rows = (
        load_generation3_m145_production_calibration_observation_rows()
    )
    raw_observation_rows = (
        load_generation3_m145_production_observation_rows()
    )
    observation_rows = materialize_generation3_production_observation_regimes(
        calibration_rows=calibration_rows,
        runtime_rows=raw_observation_rows,
    )
    canonical_bar_rows = (
        load_generation3_m145_production_canonical_bar_rows()
    )

    return build_generation3_m145_historical_result_payload(
        observation_rows=observation_rows,
        canonical_bar_rows=canonical_bar_rows,
        runtime_implementation_identity=(
            GENERATION3_POST_M144_FRESH_HISTORICAL_RUNTIME_EXECUTION_AUTHORIZATION_IDENTITY
        ),
        runtime_input_preflight_identity=(
            GENERATION3_PRODUCTION_RUNTIME_INGRESS_INPUT_IDENTITY_FREEZE_IDENTITY
        ),
    )
