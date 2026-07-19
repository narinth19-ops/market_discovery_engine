
# Market Discovery Engine
# Baseline Edge Discovery Report


## 1. Objective

Discover statistical market properties from real XAUUSD market data.

The system is designed to discover mathematical market properties,
not trading strategies, signals, or rules.


## 2. Dataset

Instrument:
XAUUSD

Source:
HistData

Coverage:
2015-2026

Validation:
- duplicate timestamps: 0
- out-of-order timestamps: 0
- invalid OHLC rows: 0


## 3. Architecture

Pipeline:

Market Data
|
Datasource
|
Market Property Layer
|
Observation Cache
|
Candidate Discovery
|
Walk Forward Validation
|
Statistical Validation
|
FDR Correction
|
Forward Validation


## 4. Discovery Result

Validated candidates:

A_VALIDATED:
34

B_CONDITIONAL:
30

Rejected:
31


## 5. Attribution Analysis

Independent contribution relationships:

Strong incremental:
7


The analysis shows that many candidate combinations
are refinements of the same underlying market property.


## 6. Validated Market Properties


 property_id              property_name                       market_state_definition                         representative_candidate     evidence_level  confidence
PROPERTY_001      VOLATILITY_HIGH_STATE                               atr_regime=high                                  atr_regime=high         BASE_STATE        HIGH
PROPERTY_002 BREAKOUT_STRENGTH_Q4_STATE atr_regime=high + breakout_strength_bucket=Q4     atr_regime=high__breakout_strength_bucket=Q4   STRONG_INCREMENT        HIGH
PROPERTY_003 BREAKOUT_STRENGTH_Q3_STATE atr_regime=high + breakout_strength_bucket=Q3     atr_regime=high__breakout_strength_bucket=Q3     WEAK_INCREMENT MEDIUM_HIGH
PROPERTY_004      RANGE_STRUCTURE_STATE    atr_regime=high + range_compression_regime atr_regime=high__range_compression_regime=normal SECONDARY_PROPERTY      MEDIUM
PROPERTY_005     PRICE_LOCATION_CONTEXT        previous_day_high_low_distance_context       atr_regime=high__pdh_distance_bucket=below   CONTEXT_MODIFIER      MEDIUM


## 7. Interpretation


The discovered structure is:


VOLATILITY HIGH STATE

        |

------------------------------

Breakout Strength State

Range Structure State

Price Location Context


The strongest independent contribution comes from
high volatility combined with breakout strength.


## 8. Research Limitations


Current baseline:

- single asset
- XAUUSD only
- price-derived properties only
- no macro data
- no news data
- no order flow data


## 9. Baseline Status


Phase 1: Edge Discovery

STATUS: COMPLETE


Future features must be evaluated against this frozen baseline.
