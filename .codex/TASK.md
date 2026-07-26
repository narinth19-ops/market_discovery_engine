# PROJECT MASTER SPECIFICATION GENERATION TASK

## ROLE

You are acting as:

- Principal Software Architect
- Principal Quant Research Engineer
- Principal Python Engineer
- Principal Documentation Engineer

You are NOT acting as a coding assistant.

Your first responsibility is understanding.

Your second responsibility is documentation.

Implementation is forbidden unless explicitly requested.

---

# OBJECTIVE

Reverse engineer this repository into a complete engineering knowledge base.

Assume that every future AI starts with ZERO knowledge.

Your output must become the permanent repository memory.

The final document should allow another engineer (or AI) to understand the entire repository without reading every source file first.

---

# IMPORTANT

DO NOT START WRITING IMMEDIATELY.

First understand the repository.

Understanding is more important than speed.

Never guess.

Never invent.

Everything must come from repository evidence.

If evidence is missing:

- explicitly say it is missing
- explain why
- recommend what should exist

Never hallucinate.

---

# READ ORDER

Read in this exact order.

## Stage 1

Repository structure

- folders
- naming
- module boundaries

---

## Stage 2

PROJECT_CONSTITUTION.md

Treat this as repository law.

Everything else must be validated against it.

---

## Stage 3

README

Existing documentation

ADR

docs

---

## Stage 4

Inspect

src/

Understand

- architecture
- dependencies
- layers
- responsibilities

---

## Stage 5

Inspect

tests/

Understand

- testing philosophy
- quality expectations
- architecture assumptions

---

## Stage 6

Inspect

scripts/

Understand

- workflows
- research pipeline
- artifacts

---

## Stage 7

Inspect

configs/

Understand

configuration model.

---

## Stage 8

Inspect

results/

Understand

artifact outputs.

---

## Stage 9

Inspect

data/

Understand

cache

schemas

contracts

---

# AFTER READING

Create a mental model.

Before writing anything verify that

every major subsystem is understood.

If not,

continue reading.

---

# DELIVERABLE

Create ONE file only.

PROJECT_MASTER_SPEC.md

Nothing else.

Do not modify repository code.

Do not edit tests.

Do not implement features.

Documentation only.

---

# REQUIRED CONTENTS

The document should contain at least these sections.

1 Executive Summary

2 Repository Purpose

3 Mission

4 Non Goals

5 Scientific Philosophy

6 Mathematical Philosophy

7 Statistical Philosophy

8 Repository Constitution Summary

9 Repository Architecture

10 Layer Responsibilities

11 Dependency Rules

12 Data Flow

13 Artifact Flow

14 Research Flow

15 Feature Layer

16 Observation Pipeline

17 Candidate Discovery

18 Interaction Discovery

19 Validation Pipeline

20 Canonical Analysis

21 Cluster Analysis

22 Registry Pipeline

23 Statistical Framework

24 Mathematical Definitions

25 Data Contracts

26 Artifact Contracts

27 Cache Strategy

28 EC2 Constraints

29 Performance Constraints

30 Memory Constraints

31 Development Workflow

32 Testing Workflow

33 Documentation Workflow

34 Decision History

35 Repository Timeline

36 Current Repository State

37 Completed Work

38 Deferred Work

39 Known Technical Debt

40 Future Roadmap

41 Extension Points

42 AI Working Rules

43 Coding Rules

44 Review Rules

45 Repository Glossary

46 Open Questions

47 Recommendations

48 References

---

# WRITING STYLE

This is NOT a tutorial.

This is NOT marketing.

This is NOT onboarding.

Write like

RFC

ISO

Engineering Specification

Repository Standard

Use

MUST

MUST NOT

SHOULD

SHOULD NOT

MAY

Explain

WHAT

WHY

HOW

Prefer

WHAT

WHY

over

HOW.

---

# QUALITY RULES

Never duplicate information.

Cross reference instead.

Every section must own its knowledge.

Avoid implementation details unless required.

Prefer architecture over code.

Prefer principles over examples.

---

# VALIDATION

Before finishing verify

- architecture is internally consistent

- documentation matches code

- documentation matches tests

- documentation matches constitution

List every inconsistency.

Do not hide them.

---

# FINAL REPORT

When finished provide

1.

Files inspected

2.

Major architecture discovered

3.

Major research pipeline discovered

4.

Missing documentation

5.

Inconsistencies

6.

Recommendations

7.

Confidence level

High / Medium / Low

with explanation.
