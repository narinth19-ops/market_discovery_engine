"""Result-free authority manifest for the first frozen Phase-2B batch."""

from __future__ import annotations

from dataclasses import dataclass, asdict
import hashlib
import json

from .execution_contract import fixed_generation1_execution_contract
from .hypothesis_contract import fixed_generation1_strategy_hypotheses


GROSS_ONLY = "GROSS_ONLY"


def _identity(value: object) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


@dataclass(frozen=True)
class IdentityPartition:
    year: int
    path: str
    sha256: str


@dataclass(frozen=True)
class Phase2BMetricContract:
    contract_version: int
    cumulative_return: str
    mean_trade_return: str
    median_trade_return: str
    win_rate: str
    profit_factor: str
    maximum_drawdown: str
    yearly_aggregation: str
    contribution_denominator: str
    exposure_fraction: str
    trade_frequency: str
    exit_rates: str
    segments: tuple[tuple[str, int, int], ...]
    classification_rules: tuple[str, ...]
    metric_contract_identity: str


def fixed_phase2b_metric_contract() -> Phase2BMetricContract:
    values = dict(
        contract_version=1,
        cumulative_return="PRIMARY_ARITHMETIC_SUM_OF_ONE_UNIT_TRADE_RETURNS_NO_COMPOUNDING",
        mean_trade_return="ARITHMETIC_MEAN_GROSS_PRICE_RETURN",
        median_trade_return="MEDIAN_GROSS_PRICE_RETURN",
        win_rate="COUNT_RETURN_GT_ZERO_DIVIDED_BY_TRADE_COUNT",
        profit_factor="SUM_POSITIVE_RETURNS_DIVIDED_BY_ABS_SUM_NEGATIVE_RETURNS",
        maximum_drawdown="MAX_PEAK_MINUS_TROUGH_ON_ADDITIVE_CUMULATIVE_RETURN_PATH_FROM_ZERO",
        yearly_aggregation="SIGNAL_ENTRY_CALENDAR_YEAR_ARITHMETIC_SUM",
        contribution_denominator="SIGNED_YEAR_RETURN_DIVIDED_BY_SUM_ABSOLUTE_YEAR_RETURNS",
        exposure_fraction="SUM_HOLDING_BARS_DIVIDED_BY_CANONICAL_MARKET_BAR_COUNT",
        trade_frequency="EXECUTED_TRADES_DIVIDED_BY_OBSERVED_CALENDAR_YEARS",
        exit_rates="EXIT_REASON_COUNT_DIVIDED_BY_EXECUTED_TRADE_COUNT",
        segments=(("EARLY", 2015, 2018), ("MIDDLE", 2019, 2022), ("LATE", 2023, 2026)),
        classification_rules=(
            "D_IF_EVENT_TRADE_RECONCILIATION_OR_EXECUTION_AUTHORITY_FAILS",
            "E_IF_FEWER_THAN_30_TRADES_OR_FEWER_THAN_3_ACTIVE_YEARS",
            "C_IF_GROSS_CUMULATIVE_OR_MEAN_RETURN_IS_NOT_POSITIVE",
            "A_IF_POSITIVE_CUMULATIVE_MEAN_AND_MEDIAN_PF_GT_1_MAJORITY_POSITIVE_YEARS_ALL_SEGMENTS_POSITIVE_AND_NO_SINGLE_YEAR_DOMINATES_ABSOLUTE_PNL",
            "B_IF_POSITIVE_CUMULATIVE_AND_MEAN_RETURN_BUT_NOT_A_C_OR_D_E",
        ),
    )
    return Phase2BMetricContract(**values, metric_contract_identity=_identity(values))


_RAW = (
    (2015,"364710198f34a8a2d0aafa75c5306dc2f21b29a4ce0fbc365c8fb837d7d86dfd"),(2016,"1934015f50b6d4fefdef5734bc06efcdefcaf67f138f7dd391a6febb6b166524"),(2017,"b97c6ecb8dbc0fa11f8f32082498573b36f0a0276e51c843b5609b16fdeb0ad7"),(2018,"dc736f1df7fa3cf1f4e61b415e116efa651cdf16afb7b01eed1f9070979e9095"),(2019,"3e36b6d016333fda2282f6937c33d6ef999402e19c80415b61d794168c3cc843"),(2020,"f1fbe3572f49246291d53fbac8825f9004b1a387f192edafeb7aef336eefbeec"),(2021,"d819ff95bf3615c32124cbe141edef5cfeaa71c58a4066b32cfe84938808972f"),(2022,"bf411f17611f5c8fa59b8a62baca8e63c095902c5720567346e7b4ae134c3390"),(2023,"74c909dc3140b2de4eccfbc57d1db9bbe9aa729afacfa4ce6446949c1f45224c"),(2024,"03dec44d8965c88eeba54e8ef5d13e31f28deca6f01fa727f9db55641bee5480"),(2025,"1b302280d4f95f9c8ecdbb293e5659ca8a86eed314a7a061635f9f73fe96c2bc"),(2026,"87d4c1da41d85923199744ca962ba015d54ee609bcf8882310770074dc5393d4"),
)
_OBS = (
    (2015,"5a50e69354a9ef9f62e4acb767a0d7b88037c0d2cc197607371814c75372a292"),(2016,"915e7583b4cc9c76b3906ab1eefc729c0459ae1105daed6cac33de1a8105d940"),(2017,"065714e851813bc70ea8204a835d30b48fe2d1ff6052ffdf8afebc46ca973e08"),(2018,"9fbe48b6f354db4e35a3d776003ff9345f7a0baf7fe26b71de1b0ad750ebd07d"),(2019,"0fe8e09dc93dc8706ef01bbab5e8d2facf2d694a1d0d47c23cbc11a99c66bcc2"),(2020,"f74d66debf1b1376bbe9d49491bce6cd7406f1771d5d6202e0dacebdf4e9fade"),(2021,"c82d8a537520639df5275fe92ebaaf556f9103f9c759deed937cc23329c2478e"),(2022,"0f6979bd6599a430604b7439415a10eaccf16673bb5bd7368bcc3b2189e080c1"),(2023,"096962a2b4b720559466f7cd272697711916d3ac9051c2bcd43351bdef6b99dc"),(2024,"65d3d075cb44580a77dec1a7204b91609b92b802c6583daf3e93cc077365e6e6"),(2025,"bb6981b7acdd85bc67ae23c311754a0352b26550f89a79873c25388daf04a729"),(2026,"5ef1a39cbaff0e0fba797ea99a9a9907bee97066de6779b7b4892f4d21566de4"),
)


@dataclass(frozen=True)
class Phase2BPreexecutionManifest:
    manifest_version: int
    repository_authority_commit: str
    execution_contract_identity: str
    strategy_hypothesis_identities: tuple[str, ...]
    raw_data_partitions: tuple[IdentityPartition, ...]
    observation_partitions: tuple[IdentityPartition, ...]
    feature_authority_identity: str
    metric_contract_identity: str
    cost_mode: str
    run_manifest_identity: str
    preexecution_run_identity: str


def build_phase2b_preexecution_manifest() -> Phase2BPreexecutionManifest:
    raw = tuple(IdentityPartition(y, f"data/unzipped/xauusd_{y}/DAT_ASCII_XAUUSD_M1_{y}.csv", h) for y,h in _RAW)
    obs = tuple(IdentityPartition(y, f"data/cache/observations/observations_{y}.parquet", h) for y,h in _OBS)
    hypotheses = tuple(x.strategy_hypothesis_identity for x in fixed_generation1_strategy_hypotheses())
    feature_authority = _identity({"feature_authority_version":1,"discovery_config_sha256":"2cb8b1290b91a589dc97f23e3044cdac72ca9c062b11eb26cab8f2aeb7e44571","features_config_sha256":"8004afd2172fe7bae595b6bc225531cfd03bb258e10c3e5a491bd06cb3a69e5a"})
    metric = fixed_phase2b_metric_contract().metric_contract_identity
    preimage = {"manifest_version":1,"repository_authority_commit":"da87e8e147390456c2cb1c1709624ceaccb3e3a3","execution_contract_identity":fixed_generation1_execution_contract().contract_identity,"strategy_hypothesis_identities":hypotheses,"raw_data_partitions":tuple(asdict(x) for x in raw),"observation_partitions":tuple(asdict(x) for x in obs),"feature_authority_identity":feature_authority,"metric_contract_identity":metric,"cost_mode":GROSS_ONLY}
    manifest_identity = _identity(preimage)
    run_identity = _identity({"run_manifest_identity":manifest_identity,"strategy_hypothesis_identities":hypotheses,"execution_contract_identity":preimage["execution_contract_identity"],"metric_contract_identity":metric,"cost_mode":GROSS_ONLY,"source_data_identity":_identity(preimage["raw_data_partitions"])})
    return Phase2BPreexecutionManifest(
        manifest_version=1,
        repository_authority_commit=preimage["repository_authority_commit"],
        execution_contract_identity=preimage["execution_contract_identity"],
        strategy_hypothesis_identities=hypotheses,
        raw_data_partitions=raw,
        observation_partitions=obs,
        feature_authority_identity=feature_authority,
        metric_contract_identity=metric,
        cost_mode=GROSS_ONLY,
        run_manifest_identity=manifest_identity,
        preexecution_run_identity=run_identity,
    )
