from pathlib import Path
import hashlib
import json

PATH = Path(
    "docs/strategy-research/generation-3/"
    "110-generation-3-raw-price-duplicate-timestamp-canonicalization-authority.json"
)

M109_IDENTITY = (
    "sha256:3ccc332b7a3f0f35f787d0f55deabc6539cf4960ba2c567b2daa118b0c5b2dfb"
)

CANONICAL_BAR_ASSEMBLY_SHA = (
    "sha256:1b61a7bcec3b2da11f18931ef7efbc6b11afc3ab944205d87d21aba106bfb5d7"
)

MONTHLY_MERGER_SHA = (
    "sha256:73a4e5813ca931d5171737c31a4294dc1408af243a45b0046024af64a192202c"
)


def _load() -> dict:
    assert PATH.exists(), PATH
    return json.loads(PATH.read_text())


def _identity(d: dict) -> str:
    payload = dict(d)
    payload.pop("raw_price_duplicate_timestamp_canonicalization_authority_identity")
    raw = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def test_m110_exists():
    assert PATH.exists()


def test_identity_recomputes():
    d = _load()
    assert (
        d["raw_price_duplicate_timestamp_canonicalization_authority_identity"]
        == _identity(d)
    )


def test_m109_is_bound():
    d = _load()
    assert d["source_m109_identity"] == M109_IDENTITY


def test_repository_authority_sources_are_bound():
    d = _load()
    assert d["canonical_bar_assembly_sha256"] == CANONICAL_BAR_ASSEMBLY_SHA
    assert d["histdata_monthly_merger_sha256"] == MONTHLY_MERGER_SHA


def test_duplicate_characterization_is_exact():
    d = _load()
    assert d["affected_years"] == list(range(2019, 2026))
    assert d["duplicate_timestamp_count_per_affected_year"] == 60
    assert d["duplicate_rows_per_affected_year"] == 120
    assert d["global_duplicate_timestamp_count"] == 420
    assert d["all_duplicate_groups_exact_payload_matches"] is True


def test_canonicalization_rule_is_exact():
    d = _load()
    assert (
        d["exact_duplicate_rule"]
        == "SAME_TIMESTAMP_AND_EXACT_IDENTICAL_OHLCV_COLLAPSE_TO_ONE_CANONICAL_SOURCE_BAR"
    )
    assert (
        d["conflicting_duplicate_rule"]
        == "SAME_TIMESTAMP_AND_CONFLICTING_OHLCV_FAIL_CLOSED"
    )


def test_duplicate_copies_are_not_separate_horizon_steps():
    d = _load()
    assert d["exact_duplicate_copy_counts_as_new_source_bar"] is False
    assert d["horizon_source_bar_count"] == 10


def test_no_dst_fold_reconstruction_is_claimed():
    d = _load()
    assert d["dst_fold_reconstruction_required"] is False
    assert d["utc_offset_reconstruction_claimed"] is False


def test_generic_canonicalizer_is_not_authority():
    d = _load()
    assert d["generic_histdata_canonicalizer_deduplicates"] is False
    assert d["generic_histdata_validator_accepts_raw_duplicates"] is False


def test_outcomes_remain_uninspected():
    d = _load()
    assert d["direction_outcomes_inspected"] is False
    assert d["forward_returns_materialized"] is False
    assert d["annual_effects_computed"] is False
    assert d["sign_flip_computed"] is False
    assert d["bh_computed"] is False


def test_runtime_still_not_authorized():
    d = _load()
    assert d["runtime_invocation_authorized"] is False


def test_terminal_disposition():
    d = _load()
    assert (
        d["terminal_disposition"]
        == "RAW_PRICE_EXACT_DUPLICATE_CANONICALIZATION_AUTHORITY_FROZEN_RUNTIME_REIMPLEMENTATION_REQUIRED"
    )
