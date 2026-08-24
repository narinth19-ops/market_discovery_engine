# Phase 2B-R1 Corrected Run Execution Record

Status: `COMPLETE — FIRST COMPLETE COMPARABLE GROSS BATCH`

- Code checkpoint: `92b7cfdd136e58f4b0772acf5a40ace85e1e4541`
- Corrected run identity: `sha256:e5376b7e3890bf3663910f5344f0f632857f0ccbfce650ff9efa906b507d8abc`
- Original failed run identity: `sha256:85cdea51b5166ddd9fd250aa31b563ed6e87084fccc47cea6b51e770d9ac1efe`
- Remediation authority: `sha256:bda4b3b40039c83f0767c75b9fc4cef12d6bda9779b4f660b5b3d51af6f65dbf`
- Batch runner identity: `sha256:2c4f8d775000641dcc79410950537f082a8705a4d482ad9c4a56f217fd33113d`
- Analysis contract identity: `sha256:45a44181739cd775a24570232e7551fb4496950b0ddbe5be3528eea0e12211d3`
- Batch result identity: `sha256:c4f72c963e320bc6a5e4c0c910519d53af61667a315705fe19019ed700fb8ed0`
- Materialized at: `2026-08-24T07:39:28.472820+00:00`
- First PnL inspection: `2026-08-24T07:39:53Z`
- Cost mode: `GROSS_ONLY`

Pre-execution authority and all 24 source partition identities passed. Raw-bar
assembly reconciled 4,016,454 source rows, 420 authorized exact duplicates,
and 4,016,034 globally chronological canonical bars. The complete-batch gate,
nine ledger hashes, nine edge-summary hashes, deterministic ledger schema,
and batch identity replay all passed before PnL inspection.

The immutable result carrier is under
`results/strategy_research/phase_2b/e5376b7e3890bf3663910f5344f0f632857f0ccbfce650ff9efa906b507d8abc/`.
The original failed-run artifacts remain separate and unchanged.

## Immutable artifact identities

| Artifact | Identity |
|---|---|
| `trade_ledgers/STRAT_G1_0001_V1.csv` | `sha256:e9f9985b2d2bcd8895ea2ae6a78a14eafd8c78f7fde0965c4a19591bd08942f3` |
| `trade_ledgers/STRAT_G1_0013_V1.csv` | `sha256:88823b7f068cb3a7a500f66b026bbf709482dea32f5e4d23a1fb9ba85700628c` |
| `trade_ledgers/STRAT_G1_0002_V1.csv` | `sha256:5ea839fda066d9b8116f2fe9f283325306d841b9f51e8d9a013df751c805ed5b` |
| `trade_ledgers/STRAT_G1_0016_V1.csv` | `sha256:1914ec65262203981fab756fcb4a4102edc8ef2c46e3e00df798f60f9a353911` |
| `trade_ledgers/STRAT_G1_0019_V1.csv` | `sha256:4012627caa347c74b5254e308b7ebcb99f0e617ea180f152f9fd06f4081e981e` |
| `trade_ledgers/STRAT_G1_0024_V1.csv` | `sha256:27c5edfc8336cb55550d812d755156404fe9e074fcb02c42c96e9b6a263f7271` |
| `trade_ledgers/STRAT_G1_0027_V1.csv` | `sha256:d979bece61f5c10d116b665eb367940df1d34439a6f06c8b8a0bfe70fb2c3aeb` |
| `trade_ledgers/STRAT_G1_0023_V1.csv` | `sha256:0daad5d5e42ee818772b1cee9b2ce7e4b03286ced99aa252d3b576ffdc8a909d` |
| `trade_ledgers/STRAT_G1_0022_V1.csv` | `sha256:20f034d347a6caf6050787b951c7fc6bf9982fac4fa08b61bd8a84c7a6b40e13` |
| `edge_summary.csv` | `sha256:dbbe89b5d8fb13bd05dfc4cc68e18aa95fcca95a21353e7ebcf8f46572d65880` |
| `yearly_summary.csv` | `sha256:63c3db1f3d3835c877ecdfd8186e2b8989fdd0666bfc08138576071d80f1dcce` |
| `segment_summary.csv` | `sha256:7f8fa03baf46c3cb6e2ee5401408908220409792bdd0c7f4d8e9ada0ba904a27` |
| `translation_assessment.csv` | `sha256:e9e4c21a3b09d4bf82b764deaada26995796f2aaed8509e5d2dca3f548f92eac` |
| `execution_diagnostics.json` | `sha256:b2d48738a795a78075f905e95283877d4f92c728aa0d8fecfeda77b0e904f011` |

The result manifest also binds all nine per-edge JSON summary identities. The
large generated result directory remains outside Git under repository policy;
these identities detect any later local mutation.
