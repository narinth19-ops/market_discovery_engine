# AI Workflow for Repository Work

## Purpose

Future AI agents begin with no assumed repository knowledge. This workflow
keeps work evidence-based, constitutionally aligned, and reproducible.

## Mandatory Reading Order

1. `PROJECT_CONSTITUTION.md`
2. Relevant accepted ADRs under `docs/decisions/`
3. [PROJECT_MASTER_SPEC.md](PROJECT_MASTER_SPEC.md)
4. The focused specification document for the task
5. Current source, tests, config, data contracts, and artifacts in scope
6. `.codex/REPOSITORY_DISCOVERY_CHECKLIST.md` when repository-wide evidence or
   recorded unknowns are needed

The specifications accelerate orientation; they never replace inspection of
code and tests being changed.

## Evidence Classification

Label statements mentally or explicitly as:

- verified fact;
- observed artifact state;
- assumption;
- hypothesis;
- inference;
- recommendation;
- speculation;
- unknown.

If repository evidence is absent, write **UNKNOWN FROM REPOSITORY EVIDENCE**.
Do not fill gaps with conventional practice.

## Task Workflow

### 1. Establish authority and scope

Identify the user-authorized operation, governing constitutional principles,
relevant ADRs, and exact files/systems in scope. Do not infer permission for a
materially different action.

### 2. Inspect before changing

Read the current implementation, adjacent interfaces, tests, configurations,
and predecessor/consumer artifacts. Check the working tree and preserve
unrelated user changes.

### 3. Build the dependency model

For research changes, trace:

```text
data -> features -> observations -> candidates -> validation
     -> selection -> analysis -> artifacts -> consumers
```

Identify leakage, reproducibility, schema, and historical-output risks.

### 4. Classify the change

Determine whether the task is:

- diagnostic/read-only;
- implementation preserving contracts;
- mathematical or statistical behavior change;
- data/artifact contract change;
- architectural change;
- research policy or scope change.

The last four may require ADR work before implementation.

### 5. Make the smallest evidence-preserving change

Respect layer boundaries, extension mechanisms, established naming, and
configuration ownership. Avoid premature abstraction. Do not rewrite unrelated
files or regenerate artifacts unless authorized and necessary.

### 6. Verify proportionally

Use existing tests and add focused tests for changed behavior. For optimized
paths, compare against the reference result. For research changes, validate
temporal ordering, statistical assumptions, inputs, output schemas, and
artifact impact.

### 7. Report honestly

Lead with the outcome. State changed files, verification performed, artifacts
regenerated or not regenerated, limitations, and remaining unknowns. Never
claim tests were run when they were only inspected.

## Research-specific Guardrails

- Do not convert a desired strategy conclusion into an upstream assumption.
- Do not use future/test data to fit current features or regimes.
- Do not treat significance as sufficient evidence.
- Do not hide negative or changed results.
- Do not alter edge acceptance or ranking without decision review.
- Do not expand the feature universe merely to avoid fixing validation
  weakness.
- Preserve input data, configuration, environment, and code provenance.

## Artifact Workflow

Before producing or consuming an artifact:

1. identify its producer;
2. validate predecessor files and schema;
3. determine whether it is intermediate, report, registry, baseline, or
   archive;
4. isolate experimental paths;
5. record code/config/data state;
6. preserve prior accepted artifacts where outputs change;
7. update [07_ARTIFACTS.md](07_ARTIFACTS.md) if the durable graph changes.

Do not assume every file in `results/` is authoritative.

## Documentation Workflow

Avoid duplicating the same source of truth:

- identity and law: `01_IDENTITY.md`;
- architecture and boundaries: `02_ARCHITECTURE.md`;
- mathematics/statistics: `03` and `04`;
- workflows: `05`;
- schemas: `06`;
- artifacts: `07`;
- current mutable facts: `12`.

Cross-reference rather than copy large sections. Current state must not be
mistaken for constitutional policy.

## Stop Conditions

Stop and request direction when:

- required authority is missing;
- a user choice materially changes the scientific result;
- an external state/change is necessary and not authorized;
- repository evidence cannot distinguish safe alternatives;
- a durable policy change needs an ADR not included in scope.
