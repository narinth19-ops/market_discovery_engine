# Invocation Root Cause

Primary classification: **E — repository root not injected by launcher**.

The runner imports `src.research...`. When Python starts the runner by its file
path, it places the runner directory—not the repository root—at the import-path
head. The failed invocation supplied neither an explicit working-directory
authority nor `PYTHONPATH`. No editable installation was present to compensate.

A controlled reproduction used the project interpreter from `/private/tmp`
with a sanitized environment and no `PYTHONPATH`. Its `sys.path` contained the
temporary working directory, standard-library paths, and the virtual
environment's site-packages, but not the repository root. Importing the Phase 3
evaluator consequently raised the same `ModuleNotFoundError` without loading
strategy data.

This is an invocation-carrier defect. It is not a protocol, evaluator, cost,
classification, ledger, or strategy-semantics defect.

