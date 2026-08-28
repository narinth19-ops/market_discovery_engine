"""Generation-3 controlled empirical-spread retry execution boundary.

This module defines the execution boundary authorized by frozen M154.

Importing this module performs no network access and creates no output
artifacts.  Real network execution is deliberately isolated behind
_execute_retry_network().
"""

from __future__ import annotations

import hashlib
import json
import lzma
import struct
import time
from pathlib import Path
from typing import Iterable

import requests


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]

GENERATION3_M154_AUTHORITY_PATH = Path(
    "docs/strategy-research/generation-3/"
    "154-generation-3-spread-acquisition-controlled-retry-authority-v1.json"
)

GENERATION3_M152_MANIFEST_PATH = Path(
    "data/external/generation3/empirical_spread/"
    "multiperiod_v1/acquisition_manifest.jsonl"
)

GENERATION3_M152_RESULT_PATH = Path(
    "results/strategy_research/generation_3/"
    "152-generation-3-multiperiod-empirical-spread-acquisition-execution-v1.json"
)

GENERATION3_M153_FORENSICS_PATH = Path(
    "results/strategy_research/generation_3/"
    "153-generation-3-spread-acquisition-missingness-forensics-v1.json"
)

GENERATION3_RETRY_MANIFEST_PATH = Path(
    "data/external/generation3/empirical_spread/"
    "multiperiod_retry_v1/acquisition_manifest.jsonl"
)

GENERATION3_RETRY_RESULT_PATH = Path(
    "results/strategy_research/generation_3/"
    "155-generation-3-spread-acquisition-controlled-retry-execution-v1.json"
)

GENERATION3_RETRY_RAW_ROOT = Path(
    "data/external/generation3/empirical_spread/"
    "multiperiod_retry_v1/raw"
)

GENERATION3_RETRY_REQUEST_TIMEOUT_SECONDS = 45
GENERATION3_RETRY_ATTEMPTS = 4
GENERATION3_RETRY_USER_AGENT = "MarketDiscoveryEngine-M154-Retry/1.0"

GENERATION3_REPRESENTATIVENESS_ASSESSMENT_AUTHORIZED = False
GENERATION3_SPREAD_DISTRIBUTION_COMPUTATION_AUTHORIZED = False
GENERATION3_ECONOMIC_EVALUATION_AUTHORIZED = False

AUTHORIZED_CELL_SCOPE = "EXACT_RETRY_UNIVERSE_ONLY"

EXPECTED_M154_AUTHORITY_IDENTITY = (
    "sha256:"
    "5ae6ec9a2a05b7dfdd2554fbd6b22a8399591bcd455c65d445fc7402ca8e5149"
)

EXPECTED_M152_MANIFEST_SHA256 = (
    "5d6ff98492e69deed1e265331bf4c2b16501707ff85842c095e8133b0c975cc7"
)

EXPECTED_M152_RESULT_SHA256 = (
    "30cebb08992f2d9347647dfb76b35ea00c494177a58973a4dd9a043c89ff64c6"
)

EXPECTED_M153_SHA256 = (
    "426f66c507362c1467be6dce9033b5740ce03081811d92c6efadfa7b33f5c767"
)


def _repository_path(path: Path) -> Path:
    if path.is_absolute():
        return path
    return REPOSITORY_ROOT / path


def _load_json(path: Path) -> dict:
    return json.loads(_repository_path(path).read_text(encoding="utf-8"))


def _load_manifest(path: Path) -> list[dict]:
    return [
        json.loads(line)
        for line in _repository_path(path)
        .read_text(encoding="utf-8")
        .splitlines()
        if line
    ]


def _authorized_retry_cell_ids() -> tuple[str, ...]:
    authority = _load_json(GENERATION3_M154_AUTHORITY_PATH)

    observed_identity = authority.get(
        "spread_acquisition_controlled_retry_authority_identity"
    )

    if observed_identity != EXPECTED_M154_AUTHORITY_IDENTITY:
        raise ValueError(
            "M154 controlled retry authority identity mismatch"
        )

    authorization = authority.get("authorization")
    if not isinstance(authorization, dict):
        raise ValueError(
            "M154 authorization object missing or invalid"
        )

    if authorization.get("network_retry_authorized") is not True:
        raise ValueError(
            "M154 does not authorize network retry"
        )

    if (
        authorization.get("authorized_cell_scope")
        != AUTHORIZED_CELL_SCOPE
    ):
        raise ValueError(
            "M154 authorized cell scope mismatch"
        )

    if (
        authorization.get("retry_may_expand_cell_universe")
        is not False
    ):
        raise ValueError(
            "M154 retry cell universe expansion is not prohibited"
        )

    if (
        authorization.get(
            "spread_values_may_influence_retry_selection"
        )
        is not False
    ):
        raise ValueError(
            "M154 spread-based retry selection is not prohibited"
        )

    if (
        authorization.get(
            "profitability_may_influence_retry_selection"
        )
        is not False
    ):
        raise ValueError(
            "M154 profitability-based retry selection is not prohibited"
        )

    if (
        authorization.get(
            "representativeness_assessment_authorized"
        )
        is not False
    ):
        raise ValueError(
            "M154 unexpectedly authorizes "
            "representativeness assessment"
        )

    if (
        authorization.get("spread_distribution_computation_authorized")
        is not False
    ):
        raise ValueError(
            "M154 unexpectedly authorizes spread distribution"
        )

    if (
        authorization.get("economic_evaluation_authorized")
        is not False
    ):
        raise ValueError(
            "M154 unexpectedly authorizes economic evaluation"
        )

    if authority.get("execution_status") != "NOT_YET_RUN":
        raise ValueError(
            "M154 execution status is not NOT_YET_RUN"
        )

    retry_universe = authority.get("retry_universe")
    if not isinstance(retry_universe, dict):
        raise ValueError(
            "M154 retry universe object missing or invalid"
        )

    if retry_universe.get("retry_cell_count") != 8907:
        raise ValueError(
            "M154 retry cell count mismatch"
        )

    retry_cell_ids = retry_universe.get("retry_cell_ids")

    if not isinstance(retry_cell_ids, list):
        raise ValueError(
            "M154 retry_cell_ids unavailable"
        )

    if len(retry_cell_ids) != 8907:
        raise ValueError(
            "M154 retry universe size mismatch"
        )

    if len(set(retry_cell_ids)) != len(retry_cell_ids):
        raise ValueError(
            "M154 retry universe contains duplicates"
        )

    if retry_cell_ids != sorted(retry_cell_ids):
        raise ValueError(
            "M154 retry universe is not canonical"
        )

    predecessor = _load_manifest(
        GENERATION3_M152_MANIFEST_PATH
    )

    predecessor_by_cell = {
        row["cell_id"]: row
        for row in predecessor
    }

    if len(predecessor) != 14400:
        raise ValueError(
            "M152 manifest row count mismatch"
        )

    if len(predecessor_by_cell) != 14400:
        raise ValueError(
            "M152 planned cell universe mismatch"
        )

    expected_retry = tuple(
        sorted(
            row["cell_id"]
            for row in predecessor
            if row["status"] == "REJECTED"
        )
    )

    if len(expected_retry) != 8907:
        raise ValueError(
            "M152 rejected retry universe size mismatch"
        )

    if tuple(retry_cell_ids) != expected_retry:
        raise ValueError(
            "M154 retry universe does not equal "
            "exact M152 rejected universe"
        )

    return tuple(retry_cell_ids)



def _canonical_hash(document: object) -> str:
    encoded = json.dumps(
        document,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")

    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def _transport_session() -> requests.Session:
    """Construct the provider HTTP session only when transport is invoked."""
    return requests.Session()


def _validate_retry_payload(
    payload: bytes,
) -> tuple[bool, int, str | None]:
    """Apply the exact M152 BI5 structural validation semantics."""
    try:
        decoded = lzma.decompress(payload)
    except lzma.LZMAError as exc:
        return (
            False,
            0,
            f"LZMA_ERROR:{type(exc).__name__}",
        )

    if not decoded or len(decoded) % 20:
        return (
            False,
            0,
            "EMPTY_OR_NON_20_BYTE_RECORD_PAYLOAD",
        )

    previous = -1
    count = 0

    for count, offset in enumerate(
        range(0, len(decoded), 20),
        1,
    ):
        millis, ask, bid, _, _ = struct.unpack(
            ">IIIff",
            decoded[offset : offset + 20],
        )

        if millis < previous or millis >= 3_600_000:
            return (
                False,
                count - 1,
                "TIMESTAMP_OUT_OF_ORDER_OR_OUTSIDE_HOUR",
            )

        if ask < bid:
            return (
                False,
                count - 1,
                "ASK_BELOW_BID",
            )

        previous = millis

    return True, count, None


def _retry_raw_path(cell_id: str) -> Path:
    """Map the frozen cell identity to the separate retry raw destination."""
    if (
        len(cell_id) != 20
        or cell_id[4] != "-"
        or cell_id[7] != "-"
        or cell_id[10] != "T"
        or cell_id[13:] != ":00:00Z"
    ):
        raise ValueError("invalid authorized retry cell identity")

    year = cell_id[0:4]
    month = cell_id[5:7]
    day = cell_id[8:10]
    hour = cell_id[11:13]

    return (
        _repository_path(GENERATION3_RETRY_RAW_ROOT)
        / year
        / month
        / day
        / f"{hour}h_ticks.bi5"
    )


def _retry_authority_document() -> dict:
    authority = _load_json(
        GENERATION3_M154_AUTHORITY_PATH
    )

    if (
        authority.get(
            "spread_acquisition_controlled_retry_authority_identity"
        )
        != EXPECTED_M154_AUTHORITY_IDENTITY
    ):
        raise ValueError(
            "M154 controlled retry authority identity mismatch"
        )

    authorization = authority.get("authorization")

    if not isinstance(authorization, dict):
        raise ValueError(
            "M154 authorization object missing or invalid"
        )

    if authorization.get("network_retry_authorized") is not True:
        raise ValueError(
            "M154 does not authorize network retry"
        )

    if (
        authorization.get(
            "authorized_cell_scope"
        )
        != AUTHORIZED_CELL_SCOPE
    ):
        raise ValueError(
            "M154 authorized retry cell scope mismatch"
        )

    if (
        authorization.get(
            "retry_may_expand_cell_universe"
        )
        is not False
    ):
        raise ValueError(
            "M154 retry cell universe expansion is not prohibited"
        )

    if (
        authorization.get(
            "spread_values_may_influence_retry_selection"
        )
        is not False
    ):
        raise ValueError(
            "M154 spread-based retry selection is not prohibited"
        )

    if (
        authorization.get(
            "profitability_may_influence_retry_selection"
        )
        is not False
    ):
        raise ValueError(
            "M154 profitability-based retry selection is not prohibited"
        )

    if (
        authorization.get(
            "representativeness_assessment_authorized"
        )
        is not False
    ):
        raise ValueError(
            "M154 unexpectedly authorizes "
            "representativeness assessment"
        )

    if (
        authorization.get(
            "spread_distribution_computation_authorized"
        )
        is not False
    ):
        raise ValueError(
            "M154 unexpectedly authorizes "
            "spread distribution computation"
        )

    if (
        authorization.get(
            "economic_evaluation_authorized"
        )
        is not False
    ):
        raise ValueError(
            "M154 unexpectedly authorizes economic evaluation"
        )

    return authority


def _authorized_predecessor_row(
    cell_id: str,
) -> dict:
    """
    Resolve an authorized retry cell from frozen M154 + M152 evidence.

    Source URL is never reconstructed here.
    """
    authority = _retry_authority_document()

    retry_universe = authority.get("retry_universe")

    if not isinstance(retry_universe, dict):
        raise ValueError(
            "M154 retry universe object missing or invalid"
        )

    retry_cell_ids = retry_universe.get(
        "retry_cell_ids"
    )

    if not isinstance(retry_cell_ids, list):
        raise ValueError(
            "M154 retry_cell_ids unavailable"
        )

    if cell_id not in retry_cell_ids:
        raise ValueError(
            "cell is outside authorized retry universe"
        )

    predecessor_rows = _load_manifest(
        GENERATION3_M152_MANIFEST_PATH
    )

    matching = [
        row
        for row in predecessor_rows
        if row.get("cell_id") == cell_id
    ]

    if len(matching) != 1:
        raise ValueError(
            "authorized retry cell predecessor row mismatch"
        )

    predecessor = matching[0]

    if predecessor.get("status") != "REJECTED":
        raise ValueError(
            "authorized retry predecessor is not rejected"
        )

    source_url = predecessor.get("source_url")

    if not isinstance(source_url, str) or not source_url:
        raise ValueError(
            "authorized retry predecessor source URL unavailable"
        )

    return predecessor


def _retry_row(
    *,
    cell_id: str,
    source_url: str,
    status: str,
    raw_path: str | None,
    raw_sha256: str | None,
    byte_count: int,
    record_count: int,
    response_headers_identity: str | None,
    reason: str | None,
) -> dict:
    return {
        "cell_id": cell_id,
        "source_url": source_url,
        "status": status,
        "raw_path": raw_path,
        "raw_sha256": raw_sha256,
        "byte_count": byte_count,
        "record_count": record_count,
        "response_headers_identity": (
            response_headers_identity
        ),
        "reason": reason,
    }


def _retry_one_authorized_cell(
    *,
    cell_id: str,
) -> dict:
    predecessor = _authorized_predecessor_row(
        cell_id
    )

    source_url = predecessor["source_url"]
    raw_path = _retry_raw_path(cell_id)

    # Retry evidence is exclusively created in the retry tree.
    # Existing bytes are never silently replaced.
    if raw_path.exists():
        raise RuntimeError(
            "retry raw destination already exists"
        )

    session = _transport_session()
    last_reason: str | None = None

    for attempt in range(
        GENERATION3_RETRY_ATTEMPTS
    ):
        try:
            response = session.get(
                source_url,
                timeout=(
                    GENERATION3_RETRY_REQUEST_TIMEOUT_SECONDS
                ),
                headers={
                    "User-Agent": (
                        GENERATION3_RETRY_USER_AGENT
                    ),
                    "Accept": "application/octet-stream",
                },
            )

            if response.status_code == 404:
                return _retry_row(
                    cell_id=cell_id,
                    source_url=source_url,
                    status="UNAVAILABLE",
                    raw_path=None,
                    raw_sha256=None,
                    byte_count=0,
                    record_count=0,
                    response_headers_identity=None,
                    reason="HTTP_404",
                )

            if response.status_code >= 400:
                last_reason = (
                    f"HTTP_{response.status_code}"
                )
                raise requests.HTTPError(
                    last_reason
                )

            payload = response.content

            headers = {
                key.lower(): value
                for key, value in response.headers.items()
                if key.lower()
                in {
                    "content-length",
                    "last-modified",
                    "etag",
                    "content-type",
                }
            }

            headers_identity = _canonical_hash(
                headers
            )

            if not payload:
                return _retry_row(
                    cell_id=cell_id,
                    source_url=source_url,
                    status="UNAVAILABLE",
                    raw_path=None,
                    raw_sha256=None,
                    byte_count=0,
                    record_count=0,
                    response_headers_identity=(
                        headers_identity
                    ),
                    reason="EMPTY_SOURCE_OBJECT",
                )

            valid, record_count, reason = (
                _validate_retry_payload(payload)
            )

            payload_sha256 = hashlib.sha256(
                payload
            ).hexdigest()

            if not valid:
                return _retry_row(
                    cell_id=cell_id,
                    source_url=source_url,
                    status="INVALID",
                    raw_path=None,
                    raw_sha256=payload_sha256,
                    byte_count=len(payload),
                    record_count=record_count,
                    response_headers_identity=(
                        headers_identity
                    ),
                    reason=reason,
                )

            # Exclusive raw publication: never replace prior retry evidence.
            raw_path.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            try:
                with raw_path.open("xb") as handle:
                    handle.write(payload)
            except FileExistsError as exc:
                raise RuntimeError(
                    "retry raw destination already exists"
                ) from exc

            try:
                relative_raw_path = (
                    raw_path.relative_to(
                        REPOSITORY_ROOT
                    ).as_posix()
                )
            except ValueError:
                # Tests may deliberately redirect the retry root.
                relative_raw_path = (
                    raw_path.as_posix()
                )

            return _retry_row(
                cell_id=cell_id,
                source_url=source_url,
                status="ACQUIRED",
                raw_path=relative_raw_path,
                raw_sha256=payload_sha256,
                byte_count=len(payload),
                record_count=record_count,
                response_headers_identity=(
                    headers_identity
                ),
                reason=None,
            )

        except (
            requests.RequestException,
        ) as exc:
            last_reason = (
                f"TRANSPORT_{type(exc).__name__}"
            )

        if (
            attempt
            < GENERATION3_RETRY_ATTEMPTS - 1
        ):
            time.sleep(1 + attempt)

    return _retry_row(
        cell_id=cell_id,
        source_url=source_url,
        status="REJECTED",
        raw_path=None,
        raw_sha256=None,
        byte_count=0,
        record_count=0,
        response_headers_identity=None,
        reason=last_reason,
    )


def _execute_retry_network(
    *,
    retry_cell_ids: Iterable[str],
) -> list[dict]:
    """
    Execute transport only for the exact caller-supplied authorized universe.

    The canonical production caller supplies the exact M154-authorized tuple.
    No sampling, substitution, expansion, or scientific inference occurs.
    """
    retry_ids = tuple(retry_cell_ids)

    if len(set(retry_ids)) != len(
        retry_ids
    ):
        raise ValueError(
            "retry cell universe contains duplicates"
        )

    return [
        _retry_one_authorized_cell(
            cell_id=cell_id,
        )
        for cell_id in retry_ids
    ]


def _publish_retry_artifacts(
    *,
    retry_cell_ids: tuple[str, ...],
    retry_rows: list[dict],
) -> None:
    manifest_path = _repository_path(
        GENERATION3_RETRY_MANIFEST_PATH
    )
    result_path = _repository_path(
        GENERATION3_RETRY_RESULT_PATH
    )

    # Fail closed before creating anything.  Neither canonical
    # destination may pre-exist.
    if manifest_path.exists() or result_path.exists():
        raise RuntimeError("retry destination already exists")

    manifest = "".join(
        json.dumps(
            row,
            sort_keys=True,
            separators=(",", ":"),
        )
        + "\n"
        for row in sorted(
            retry_rows,
            key=lambda value: value["cell_id"],
        )
    )

    result = {
        "schema_version": 1,
        "feature": (
            "GENERATION3_SPREAD_ACQUISITION_"
            "CONTROLLED_RETRY_EXECUTION_V1"
        ),
        "controlled_retry_authority_identity": (
            EXPECTED_M154_AUTHORITY_IDENTITY
        ),
        "authorized_cell_scope": AUTHORIZED_CELL_SCOPE,
        "authorized_retry_cell_count": len(
            retry_cell_ids
        ),
        "retry_manifest_path": (
            GENERATION3_RETRY_MANIFEST_PATH.as_posix()
        ),
        "retry_row_count": len(retry_rows),
        "representativeness_assessment": (
            "NOT_YET_RUN"
        ),
        "spread_distribution_computed": False,
        "economic_evaluation": "NOT_YET_RUN",
        "validation_mode": "FAIL_CLOSED",
    }

    result_text = (
        json.dumps(
            result,
            indent=2,
            sort_keys=True,
        )
        + "\n"
    )

    manifest_created = False
    result_created = False

    try:
        manifest_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )
        result_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        # Re-check immediately before first publication in case the
        # filesystem changed after the initial guard.
        if manifest_path.exists() or result_path.exists():
            raise RuntimeError(
                "retry destination already exists"
            )

        manifest_path.write_text(
            manifest,
            encoding="utf-8",
        )
        manifest_created = True

        result_path.write_text(
            result_text,
            encoding="utf-8",
        )
        result_created = True

    except BaseException:
        # Roll back only destinations created by this publication
        # attempt.  Pre-existing evidence is never removed.
        if result_created and result_path.exists():
            result_path.unlink()

        if manifest_created and manifest_path.exists():
            manifest_path.unlink()

        raise



def execute_generation3_spread_acquisition_controlled_retry_v1() -> None:
    """Enter the exact M154-authorized retry execution boundary."""
    # Scientific scope: EXACT_RETRY_UNIVERSE_ONLY.
    manifest_path = _repository_path(GENERATION3_RETRY_MANIFEST_PATH)
    result_path = _repository_path(GENERATION3_RETRY_RESULT_PATH)

    if manifest_path.exists() or result_path.exists():
        raise RuntimeError("retry destination already exists")

    retry_cell_ids = _authorized_retry_cell_ids()

    retry_rows = _execute_retry_network(
        retry_cell_ids=retry_cell_ids,
    )

    _publish_retry_artifacts(
        retry_cell_ids=retry_cell_ids,
        retry_rows=retry_rows,
    )
