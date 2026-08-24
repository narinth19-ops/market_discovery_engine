"""Complete identity-bearing Generation-1 strategy hypothesis authority."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re

from .execution_contract import fixed_generation1_execution_contract


_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")


def _identity(value: object) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


@dataclass(frozen=True)
class StrategyHypothesisContract:
    contract_version: int
    strategy_hypothesis_id: str
    source_edge_id: str
    source_set_identity: str
    common_universe_predicates: tuple[str, ...]
    edge_predicates: tuple[str, ...]
    complete_condition: tuple[str, ...]
    trade_direction: int
    execution_contract_identity: str
    strategy_hypothesis_identity: str

    def compute_identity(
        self,
        *,
        common_universe_predicates: tuple[str, ...] | None = None,
        edge_predicates: tuple[str, ...] | None = None,
        execution_contract_identity: str | None = None,
    ) -> str:
        common = self.common_universe_predicates if common_universe_predicates is None else common_universe_predicates
        edge = self.edge_predicates if edge_predicates is None else edge_predicates
        complete = tuple(sorted(common + edge))
        return compute_strategy_hypothesis_identity(
            contract_version=self.contract_version,
            strategy_hypothesis_id=self.strategy_hypothesis_id,
            source_edge_id=self.source_edge_id,
            source_set_identity=self.source_set_identity,
            common_universe_predicates=common,
            edge_predicates=edge,
            complete_condition=complete,
            trade_direction=self.trade_direction,
            execution_contract_identity=(
                self.execution_contract_identity
                if execution_contract_identity is None
                else execution_contract_identity
            ),
        )

    def __post_init__(self) -> None:
        if self.common_universe_predicates != ("atr_regime=high",):
            raise ValueError("common universe must be exactly atr_regime=high")
        if not self.edge_predicates or len(set(self.edge_predicates)) != len(self.edge_predicates):
            raise ValueError("edge_predicates must be non-empty and unique")
        if self.complete_condition != tuple(sorted(self.common_universe_predicates + self.edge_predicates)):
            raise ValueError("complete_condition does not match canonical predicates")
        if self.trade_direction != -1:
            raise ValueError("trade_direction must preserve frozen short authority")
        for value in (self.source_set_identity, self.execution_contract_identity, self.strategy_hypothesis_identity):
            if _IDENTITY.fullmatch(value) is None:
                raise ValueError("identity fields must be canonical SHA-256 identities")
        if self.strategy_hypothesis_identity != self.compute_identity():
            raise ValueError("strategy_hypothesis_identity does not match complete authority")


def compute_strategy_hypothesis_identity(**values: object) -> str:
    return _identity(values)


_SPECS = (
    ("STRAT_G1_0001_V1", "EDGE_G1_0001", "f52dc1efd7dd9841161fcba57639043fdcc0352ef0883da0a809bdc427e148c9", ("breakout_strength_bucket=Q3", "parkinson_volatility_regime=high", "pdl_distance_bucket=above")),
    ("STRAT_G1_0013_V1", "EDGE_G1_0013", "546c30b02c1d38fdebd3b10b193840dee19b8248ccd346c209eda0786f2aa3b6", ("pdh_distance_bucket=below", "pdl_distance_bucket=above", "range_compression_regime=normal")),
    ("STRAT_G1_0002_V1", "EDGE_G1_0002", "214c040140d65d7f153831759a5ad72f23a3b6e2be7c361b6d6ac58d40060e35", ("parkinson_volatility_regime=high", "pdh_distance_bucket=below", "weekday=Wednesday")),
    ("STRAT_G1_0016_V1", "EDGE_G1_0016", "261e02fd8c81d8129c07c0fa0dce5f02c903bd679a9c574923a4c66913595514", ("pdh_distance_bucket=below", "session=London")),
    ("STRAT_G1_0019_V1", "EDGE_G1_0019", "024dc0694767e0fc5629b64ebdb953a40f50ebad6827362973327918063fa151", ("weekday=Wednesday",)),
    ("STRAT_G1_0024_V1", "EDGE_G1_0024", "8b93871a30fb0d1c376e58bb2839baf6a03fc68376bbb74e88daa775d6079754", ("session=London", "weekday=Thursday")),
    ("STRAT_G1_0027_V1", "EDGE_G1_0027", "c5f231fb7c1215feca1e0d49caacf7e0b1bc8f08e654a3d5848f15e9e46a3570", ("breakout_strength_bucket=Q2", "pdl_distance_bucket=above")),
    ("STRAT_G1_0023_V1", "EDGE_G1_0023", "23c3b05004d6d03b513a882646a025589a28fb12850f22a92ac63cf996c27a3d", ("breakout_strength_bucket=Q2", "parkinson_volatility_regime=high")),
    ("STRAT_G1_0022_V1", "EDGE_G1_0022", "a03c400603db5653a0b4396159032c9585ecebe8378a5e3ec0694bcdac5cbdc6", ("breakout_strength_bucket=Q3",)),
)


def fixed_generation1_strategy_hypotheses() -> tuple[StrategyHypothesisContract, ...]:
    execution = fixed_generation1_execution_contract().contract_identity
    values = []
    for hypothesis_id, edge_id, source_digest, edge_predicates in _SPECS:
        common = ("atr_regime=high",)
        complete = tuple(sorted(common + edge_predicates))
        fields = dict(
            contract_version=1,
            strategy_hypothesis_id=hypothesis_id,
            source_edge_id=edge_id,
            source_set_identity="sha256:" + source_digest,
            common_universe_predicates=common,
            edge_predicates=edge_predicates,
            complete_condition=complete,
            trade_direction=-1,
            execution_contract_identity=execution,
        )
        values.append(StrategyHypothesisContract(
            **fields,
            strategy_hypothesis_identity=compute_strategy_hypothesis_identity(**fields),
        ))
    return tuple(values)
