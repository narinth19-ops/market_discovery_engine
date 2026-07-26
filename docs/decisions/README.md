# Architecture Decision Records

This directory contains Architecture Decision Records (ADRs) for Market Discovery Engine.

An ADR records a significant and durable decision affecting repository architecture, research methodology, data contracts, scientific governance, or long-term project scope.

---

## Authority

Repository documentation follows this authority hierarchy:

1. `PROJECT_CONSTITUTION.md`
2. Accepted ADRs relevant to the decision
3. Domain source-of-truth documents
4. `AGENTS.md`
5. `README.md`
6. Comments, examples, generated reports, and historical notes

The Constitution is the highest authority for enduring repository principles.

Accepted ADRs may revise earlier architectural, methodological, or governance decisions, but they MUST NOT silently override the Constitution.

When an ADR changes active repository behavior, all affected source-of-truth documents, tests, and implementations MUST be updated.

An ADR records why a decision was made. It does not replace the current domain documentation describing how the repository works.

---

## Purpose

ADRs exist to preserve the reasoning behind important decisions.

They should make it possible for a future contributor or AI agent to understand:

- what problem existed;
- what evidence was available;
- what decision was made;
- which alternatives were considered;
- which trade-offs were accepted;
- how the decision should be validated;
- what later decision replaced it, if applicable.

ADRs are not meeting notes, implementation logs, or general project documentation.

---

## When an ADR Is Required

An ADR MUST be created when a proposed decision:

- changes an architectural boundary;
- changes dependency direction between major components;
- changes the research pipeline;
- changes the statistical validation pipeline;
- changes the definition of a statistical edge;
- changes edge acceptance, rejection, ranking, or robustness criteria;
- changes a statistical methodology;
- changes a durable data contract;
- changes a durable artifact contract;
- changes repository scope;
- changes scientific or documentation governance;
- introduces a durable cross-module design constraint;
- accepts a significant long-term trade-off;
- supersedes a previously accepted ADR.

An ADR SHOULD be created when a decision:

- is difficult or expensive to reverse;
- materially affects multiple modules;
- affects reproducibility;
- changes resource or scalability assumptions;
- is likely to require its rationale in the future;
- resolves a disagreement involving architecture, mathematics, statistics, or governance.

---

## When an ADR Is Not Required

An ADR is normally unnecessary for:

- bug fixes that restore documented behavior;
- internal refactoring that preserves public contracts and research outputs;
- test additions that do not change policy;
- dependency upgrades without architectural consequences;
- editorial documentation corrections;
- temporary experiments;
- routine implementation details;
- local performance improvements that preserve all observable contracts;
- generated research results.

Temporary experiments MUST NOT become production architecture without the appropriate review and ADR when one is required.

When uncertain, prefer a short proposed ADR over silently introducing a durable decision.

---

## File Naming

ADR files MUST use this format:

```text
ADR-NNNN-short-kebab-case-title.md

# ADR-NNNN: Title

- Status:
- Date:
- Decision Owners:
- Supersedes:
- Superseded By:

## Context

## Decision

## Rationale

## Alternatives Considered

## Consequences

### Positive

### Negative

### Risks

## Validation

## Implementation Impact

## Documentation Impact
