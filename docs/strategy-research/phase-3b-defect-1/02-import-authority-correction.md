# Import Authority Correction

The canonical Phase 3B invocation authority is the tracked launcher
`scripts/run_phase3b.py` with an explicit, validated repository root.

The launcher supplies both of the child-process authorities:

- working directory = validated repository root;
- `PYTHONPATH` = validated repository root.

It does not mutate `sys.path`, change packaging, or alter the preserved runner.
Its result-free `--probe` imports the required strategy modules and verifies the
frozen scientific-run-manifest identity without calling the runner or loading a
Phase 2B ledger.

Corrected execution form (authorized for the next milestone, not executed here):

```text
.venv/bin/python scripts/run_phase3b.py \
  --execute \
  --repository-root /Users/narinthongyoo/market_discovery_engine \
  --runner results/strategy_research/phase_3b/f161be6f15c3f93c1f39d08482265e1abedc98a806f3beda048091e8f0d85be7/phase3b_runner.py
```

- Corrected code authority commit: `a675fe37a2f013391bc86d4d999ef21e64270d85`
- Launcher identity: `sha256:6c9d5b765562e8b84e9142fd5ed65c5e54faad31d4d9c04f1e8c357d17ee36f1`
- Preserved runner identity: `sha256:48149c7be7306af512db95f742c76b5584bf0354c05ddf0989d28ee52eb78952`
- Invocation-authority identity: `sha256:00d78d554f9672f59e89275d9ed7a51ce1a71d034642a95a9a810e4464e2efc2`

