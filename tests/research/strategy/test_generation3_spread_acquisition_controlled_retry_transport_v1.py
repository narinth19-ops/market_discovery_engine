import hashlib
import json
import lzma
import struct
from pathlib import Path

import pytest
import requests

from src.research.strategy import (
    generation3_spread_acquisition_controlled_retry_execution_v1 as m,
)


M152_MANIFEST = Path(
    "data/external/generation3/empirical_spread/"
    "multiperiod_v1/acquisition_manifest.jsonl"
)


def _m152_rows():
    return [
        json.loads(line)
        for line in M152_MANIFEST.read_text().splitlines()
    ]


def _valid_payload():
    decoded = b"".join(
        [
            struct.pack(
                ">IIIff",
                0,
                200000,
                199900,
                1.0,
                1.0,
            ),
            struct.pack(
                ">IIIff",
                1000,
                200100,
                200000,
                1.0,
                1.0,
            ),
        ]
    )
    return lzma.compress(decoded)


class Response:
    def __init__(
        self,
        *,
        status_code=200,
        content=b"",
        headers=None,
    ):
        self.status_code = status_code
        self.content = content
        self.headers = headers or {}


class Session:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def get(self, url, **kwargs):
        self.calls.append((url, kwargs))

        if not self.responses:
            raise AssertionError("unexpected network call")

        value = self.responses.pop(0)

        if isinstance(value, BaseException):
            raise value

        return value


def test_transport_uses_frozen_m152_source_url_not_reconstructed_url(
    monkeypatch,
    tmp_path,
):
    rows = _m152_rows()
    predecessor = next(
        row
        for row in rows
        if row["status"] == "REJECTED"
    )

    cell_id = predecessor["cell_id"]
    expected_url = predecessor["source_url"]

    session = Session(
        [
            Response(
                content=_valid_payload(),
                headers={
                    "content-type": "application/octet-stream",
                },
            )
        ]
    )

    monkeypatch.setattr(
        m,
        "_transport_session",
        lambda: session,
    )
    monkeypatch.setattr(
        m,
        "GENERATION3_RETRY_RAW_ROOT",
        tmp_path / "raw",
    )

    observed = m._retry_one_authorized_cell(
        cell_id=cell_id,
    )

    assert len(session.calls) == 1
    assert session.calls[0][0] == expected_url
    assert observed["cell_id"] == cell_id
    assert observed["source_url"] == expected_url
    assert observed["status"] == "ACQUIRED"


def test_transport_rejects_cell_outside_exact_m154_universe(
    monkeypatch,
):
    monkeypatch.setattr(
        m,
        "_transport_session",
        lambda: pytest.fail(
            "network must not be reached"
        ),
    )

    with pytest.raises(
        ValueError,
        match="authorized retry",
    ):
        m._retry_one_authorized_cell(
            cell_id="2099-01-01T00:00:00Z",
        )


def test_successful_payload_is_validated_hashed_and_written_only_to_retry_root(
    monkeypatch,
    tmp_path,
):
    predecessor = next(
        row
        for row in _m152_rows()
        if row["status"] == "REJECTED"
    )

    payload = _valid_payload()
    retry_root = tmp_path / "retry-raw"

    session = Session(
        [
            Response(
                content=payload,
                headers={
                    "etag": '"abc"',
                    "content-type": "application/octet-stream",
                },
            )
        ]
    )

    monkeypatch.setattr(
        m,
        "_transport_session",
        lambda: session,
    )
    monkeypatch.setattr(
        m,
        "GENERATION3_RETRY_RAW_ROOT",
        retry_root,
    )

    row = m._retry_one_authorized_cell(
        cell_id=predecessor["cell_id"],
    )

    assert row["status"] == "ACQUIRED"
    assert row["raw_sha256"] == hashlib.sha256(
        payload
    ).hexdigest()
    assert row["byte_count"] == len(payload)
    assert row["record_count"] == 2
    assert row["reason"] is None

    raw_path = Path(row["raw_path"])

    assert raw_path.is_file()
    assert raw_path.read_bytes() == payload
    assert retry_root in raw_path.parents

    assert (
        "multiperiod_v1/raw"
        not in raw_path.as_posix()
    )


def test_http_404_is_structurally_unavailable_without_retry(
    monkeypatch,
    tmp_path,
):
    predecessor = next(
        row
        for row in _m152_rows()
        if row["status"] == "REJECTED"
    )

    session = Session(
        [
            Response(
                status_code=404,
            )
        ]
    )

    monkeypatch.setattr(
        m,
        "_transport_session",
        lambda: session,
    )
    monkeypatch.setattr(
        m,
        "GENERATION3_RETRY_RAW_ROOT",
        tmp_path / "raw",
    )

    row = m._retry_one_authorized_cell(
        cell_id=predecessor["cell_id"],
    )

    assert len(session.calls) == 1
    assert row["status"] == "UNAVAILABLE"
    assert row["reason"] == "HTTP_404"
    assert row["raw_path"] is None


def test_empty_object_is_structurally_unavailable_without_retry(
    monkeypatch,
    tmp_path,
):
    predecessor = next(
        row
        for row in _m152_rows()
        if row["status"] == "REJECTED"
    )

    session = Session(
        [
            Response(
                status_code=200,
                content=b"",
            )
        ]
    )

    monkeypatch.setattr(
        m,
        "_transport_session",
        lambda: session,
    )
    monkeypatch.setattr(
        m,
        "GENERATION3_RETRY_RAW_ROOT",
        tmp_path / "raw",
    )

    row = m._retry_one_authorized_cell(
        cell_id=predecessor["cell_id"],
    )

    assert len(session.calls) == 1
    assert row["status"] == "UNAVAILABLE"
    assert row["reason"] == "EMPTY_SOURCE_OBJECT"


def test_invalid_payload_is_terminal_invalid_and_not_written(
    monkeypatch,
    tmp_path,
):
    predecessor = next(
        row
        for row in _m152_rows()
        if row["status"] == "REJECTED"
    )

    retry_root = tmp_path / "raw"

    session = Session(
        [
            Response(
                content=b"not-lzma",
            )
        ]
    )

    monkeypatch.setattr(
        m,
        "_transport_session",
        lambda: session,
    )
    monkeypatch.setattr(
        m,
        "GENERATION3_RETRY_RAW_ROOT",
        retry_root,
    )

    row = m._retry_one_authorized_cell(
        cell_id=predecessor["cell_id"],
    )

    assert len(session.calls) == 1
    assert row["status"] == "INVALID"
    assert row["reason"].startswith("LZMA_ERROR:")
    assert row["raw_path"] is None

    assert not retry_root.exists()


def test_transport_failure_uses_fixed_retry_policy_then_unresolved(
    monkeypatch,
    tmp_path,
):
    predecessor = next(
        row
        for row in _m152_rows()
        if row["status"] == "REJECTED"
    )

    session = Session(
        [
            requests.ConnectionError("one"),
            requests.ConnectionError("two"),
            requests.ConnectionError("three"),
            requests.ConnectionError("four"),
        ]
    )

    sleeps = []

    monkeypatch.setattr(
        m,
        "_transport_session",
        lambda: session,
    )
    monkeypatch.setattr(
        m,
        "GENERATION3_RETRY_RAW_ROOT",
        tmp_path / "raw",
    )
    monkeypatch.setattr(
        m.time,
        "sleep",
        sleeps.append,
    )

    row = m._retry_one_authorized_cell(
        cell_id=predecessor["cell_id"],
    )

    assert len(session.calls) == 4
    assert sleeps == [1, 2, 3]
    assert row["status"] == "REJECTED"
    assert row["reason"] == (
        "TRANSPORT_ConnectionError"
    )
    assert row["raw_path"] is None


def test_5xx_uses_same_fixed_retry_policy(
    monkeypatch,
    tmp_path,
):
    predecessor = next(
        row
        for row in _m152_rows()
        if row["status"] == "REJECTED"
    )

    session = Session(
        [
            Response(status_code=503),
            Response(status_code=503),
            Response(status_code=503),
            Response(status_code=503),
        ]
    )

    sleeps = []

    monkeypatch.setattr(
        m,
        "_transport_session",
        lambda: session,
    )
    monkeypatch.setattr(
        m,
        "GENERATION3_RETRY_RAW_ROOT",
        tmp_path / "raw",
    )
    monkeypatch.setattr(
        m.time,
        "sleep",
        sleeps.append,
    )

    row = m._retry_one_authorized_cell(
        cell_id=predecessor["cell_id"],
    )

    assert len(session.calls) == 4
    assert sleeps == [1, 2, 3]
    assert row["status"] == "REJECTED"


def test_batch_transport_preserves_exact_input_universe_and_order(
    monkeypatch,
):
    retry_ids = tuple(
        row["cell_id"]
        for row in _m152_rows()
        if row["status"] == "REJECTED"
    )[:3]

    observed = []

    def fake_one(*, cell_id):
        observed.append(cell_id)
        return {
            "cell_id": cell_id,
            "status": "REJECTED",
        }

    monkeypatch.setattr(
        m,
        "_retry_one_authorized_cell",
        fake_one,
    )

    rows = m._execute_retry_network(
        retry_cell_ids=retry_ids,
    )

    assert tuple(observed) == retry_ids
    assert tuple(
        row["cell_id"]
        for row in rows
    ) == retry_ids


def test_transport_does_not_authorize_scientific_inference():
    source = Path(m.__file__).read_text()

    assert (
        "representativeness_assessment_authorized = True"
        not in source
    )
    assert (
        "economic_evaluation_authorized = True"
        not in source
    )
    assert (
        "spread_distribution_computation_authorized = True"
        not in source
    )
