# Artifact System

## Purpose

Artifacts are research evidence and stage boundaries. They are not incidental
logs when they encode experimental conclusions, failures, boundaries, or
historical comparisons. The Constitution requires historical result changes
to remain visible.

## Primary Dependency Chain

```text
observation cache
  -> discovery fold stream
  -> walk-forward + ranking + forward + survival
  -> statistical validation
  -> stability and contributions
  -> selection report
  -> validated edge registry
  -> patterns, canonical patterns, clusters
  -> expansion candidates and folds
  -> refinement families
  -> canonical representatives and cluster/property maps
  -> baseline quality and snapshot
```

## Observation and Boundary Artifacts

| Artifact | Producer | Consumers |
|---|---|---|
| `data/cache/observations/observations_<year>.parquet` | `build_observation_cache.py` | discovery, validation, expansion, baseline stability |
| `data/cache/boundaries/*.json` | `build_feature_boundaries.py` | artifact quantile state |
| download checkpoints | resumable download workflow | future download runs |

## Discovery Artifacts

| Artifact | Meaning | Principal consumers |
|---|---|---|
| `.candidate_discovery_summaries.csv` | streamed fold intermediate | discovery finalization |
| `candidate_discovery_walk_forward.csv` | yearly candidate folds | ranking, stability, edge stability, quality |
| `candidate_discovery_ranking.csv` | aggregate discovery ranking | statistical validation, registry |
| `candidate_discovery_forward_report.csv` | designated forward evidence | registry |
| `candidate_discovery_timing.csv` | per-candidate timing | performance analysis |
| `candidate_feature_summary.csv` | feature/value performance summary | researcher |
| `candidate_feature_importance.csv` | feature coverage/performance summary | researcher |
| `interaction_survival_report.csv` | candidate temporal survival | registry, contributions |
| `candidate_stability.csv` | fold stability/reliability | registry, interactions, expansion |
| `candidate_three_way_interactions.csv` | triple/parent relationships | expansion and attribution |

Focused-discovery equivalents use the `focused_` prefix and are isolated from
the baseline filenames.

## Statistical and Registry Artifacts

| Artifact | Meaning |
|---|---|
| `validated_edge_report.csv` | ranking joined with effect, power, p-value, FDR |
| `validated_edge_selection_report.csv` | decision and failed-rule evidence for every candidate |
| `validated_edge_selection_summary.csv` | selection totals |
| `validated_edge_failure_summary.csv` | rejection counts by rule |
| `validated_edge_registry.csv` | accepted edge records |
| `validated_edge_robustness_ranking.csv` | accepted edges ranked by combined robustness evidence |
| `validated_edge_pattern_summary.csv` | aggregated predicate patterns |
| `validated_edge_pattern_ranking.csv` | pattern evidence and ranking |
| `validated_edge_pattern_dominance.csv` | parent-child incremental comparisons |
| `validated_edge_canonical_patterns.csv` | selected canonical patterns |
| `validated_edge_clusters.csv` | pattern clusters and representatives |
| `validated_edge_candidate_pattern_lineage.csv` | descriptive candidate-to-canonical-pattern-to-cluster membership with complete candidate dispositions |
| `validated_edge_candidate_pattern_lineage.provenance.json` | deterministic lineage identity, source run, input hashes, parameters, and Git revision |
| `validated_candidate_property_contribution.csv` | threshold-free candidate-property contribution summaries from complete paired child-parent fold evidence |
| `validated_candidate_property_contribution_folds.csv` | signed annual child-parent `mean_r` differences underlying supported contribution summaries |
| `validated_candidate_property_contribution.provenance.json` | deterministic HP-LOPO identity, immutable child/parent evidence, input hashes, methods, and schema versions |

Contribution artifacts cover single features, pairs, triples, and frequency.

Lineage membership is descriptive only. It does not assign candidate
dominance, equivalence, redundancy, superiority, or replacement status.

Threshold-free contribution artifacts report continuous descriptive evidence.
They do not assign practical importance, significance, equivalence,
redundancy, dominance, causality, trading usefulness, or registry eligibility.

## Expansion and Refinement Artifacts

Expansion artifacts progress through proposals, `candidate_expansion.csv`,
walk-forward, ranking, stability, incremental analysis, audits, dominance,
survivors, hierarchy, and registry overlap.

Refinement artifacts progress through validated refinement registry, family
hierarchy, overlap, ranking, temporal robustness, property registry,
dominance, expansion frontier, completeness, and cluster overlap.

The current script-visible canonical/cluster outputs are:

- `canonical_edge_research_summary.csv`;
- `canonical_edge_representative_registry.csv`;
- `canonical_edge_map_summary.csv`;
- `cluster_robustness_ranking.csv`;
- `cluster_property_consolidation.csv`;
- `canonical_property_attribution.csv`;
- `canonical_property_dependency_map.csv`;
- `canonical_dependency_audit_report.csv`.

## Baseline Artifacts

| Artifact | Meaning |
|---|---|
| `validated_market_properties_registry.csv` | five frozen/current property records |
| `baseline_candidate_stability.csv` | stability for baseline-selected candidates |
| `baseline_property_survival_report.csv` | property-level survival |
| `baseline_edge_discovery_report.md` | narrative Phase 1 conclusion |
| `baseline_snapshot.json` | dataset, coverage, counts, status, Git revision |

The snapshot records 34 validated edges and five properties at commit
`ea03e51262933589dd817c01626cc835a05e5cfd`. The active later edge registry has
248 rows. These are distinct evidenced states; documentation does not define a
single supersession lifecycle.

## Archives and Logs

Historical directories preserve pre-Parkinson, pre-readiness,
pre-production-restore, partial-run, and pre-registry states. Active log files
record discovery/registry runs; three are empty.

Archives demonstrate an intent to preserve history, but no formal naming,
retention, recovery, or authority policy exists.

## Artifacts Without Current Producers

Several current result files are not referenced by present script filenames,
including core-edge ablation/synergy/stability research, canonical-motif
research, focused search-gap planning, and some final/summary outputs. Their
schemas and contents are evidence, but their exact producers and
reproduction commands are unknown.

## Reproducibility Rules

Before treating an artifact as reproducible, identify:

- input data and coverage;
- configuration;
- producing code and Git revision;
- predecessor artifacts;
- schema;
- random state if applicable;
- partial-year policy;
- exact output path.

Most CSVs do not embed this metadata. Do not infer it from file modification
time alone.

## Artifact Invariants

- Do not silently discard negative or contradictory results.
- Preserve provenance where available.
- Do not mix focused/experimental outputs into baseline paths.
- Treat intermediate streams differently from accepted registries.
- Validate schemas at stage boundaries.
- If a changed method changes historical outputs, record and investigate the
  change.
