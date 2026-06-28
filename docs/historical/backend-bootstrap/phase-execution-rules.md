# Phase Execution Rules

**Status:** Accepted

## Purpose

This document defines the mandatory execution rules for implementing the CMD Portfolio Backend.

This document governs:

* Phase execution
* Scope control
* Phase validation
* Phase completion
* Increment sizing
* Refactoring permissions
* Bootstrap alignment
* Change management

Its purpose is to prevent scope drift, phase violations, and uncontrolled implementation.

---

# 1. Authority

## Bootstrap Authority

The implementation roadmap is defined by:

```text
backend-bootstrap-plan-v1.0.md
```

This document is the authoritative source for:

* Phase Order
* Goals
* Features
* Deliverables
* Completion Criteria

---

## Rule

If implementation work conflicts with the Bootstrap Plan:

```text
Bootstrap Plan Wins
```

Always.

---

# 2. Document Authority Hierarchy

When multiple documents appear to conflict, authority is resolved in the following order:

```text
1. backend-project-rules.md

2. backend-master-spec-v1.0.md

3. backend-domain-model-v1.0.md

4. database-design-v1.0.md

5. backend-bootstrap-plan-v1.0.md

6. .cursor/rules/*
```

---

## Rule

Documents lower in the hierarchy must never contradict documents above them.

---

# 3. Phase Alignment

Before implementation begins, phase alignment is mandatory.

---

## Required Validation

Every implementation request must validate:

```text
Current Phase

Phase Number

Phase Name

Goals

Features

Deliverables

Requested Work
```

against the Bootstrap Plan.

---

## Required Output

Implementation must begin with:

```text
PHASE ALIGNMENT

Phase Number:

Phase Name:

Goals:

Deliverables:

Requested Work:

Alignment Result:
PASS / FAIL
```

---

## Failure Rule

If alignment fails:

```text
STOP IMPLEMENTATION
```

No code generation is allowed.

---

# 4. Phase Scope Control

Only the current phase may be implemented.

---

## Allowed

```text
Current Phase Features

Current Phase Deliverables

Current Phase Dependencies
```

---

## Forbidden

```text
Future Phase Features

Future Phase Endpoints

Future Phase Aggregates

Future Phase Repositories

Future Phase Tables

Future Phase APIs
```

---

# 5. Future Phase Protection

Future phase implementation is prohibited.

---

## Rule

Do not implement:

```text
Future Modules

Future Use Cases

Future Queries

Future Contracts

Future Endpoints
```

even if they are known to exist.

---

## Principle

Knowing that a feature will exist later is not permission to implement it now.

---

# 6. Placeholder Policy

Placeholder implementations are forbidden.

---

## Forbidden Examples

```python
class FutureProjectRepository:
    pass
```

```python
def future_search():
    raise NotImplementedError()
```

```python
# TODO: Implement in Phase 7
```

when the code exists solely for a future phase.

---

## Rule

Code must only exist when its phase is active.

---

# 7. Smallest Meaningful Increment

Implementation must proceed in small increments.

---

## Goal

Deliver:

```text
Smallest Meaningful Increment
```

not:

```text
Entire Phase At Once
```

---

## Example

Phase 1:

Good:

```text
Step 1
Project Skeleton

Step 2
Settings

Step 3
Logging

Step 4
Database Configuration
```

Bad:

```text
Implement Entire Foundation Phase
```

in a single change.

---

# 8. Scope Expansion Requests

Users may request work outside the active phase.

---

## Rule

The request must be validated against the Bootstrap Plan.

---

## Example

Current Phase:

```text
Phase 2
```

Request:

```text
Implement Search
```

Result:

```text
Rejected

Reason:
Search belongs to Phase 7
```

---

## Required Response

Every rejection must explain:

```text
Why It Is Rejected

Which Phase Owns It
```

---

# 9. Refactoring Rules

Refactoring is restricted.

---

## Allowed

```text
Bug Fixes

Architecture Violations

Approved Refactors

Code Required To Complete Current Phase
```

---

## Forbidden

```text
Personal Preference Refactors

Unrequested Style Refactors

Cross-Project Reorganization

Phase-Unrelated Changes
```

---

## Principle

Do not destabilize completed work.

---

# 10. Phase Entry Criteria

A phase may begin only if the previous phase is complete.

---

## Required Conditions

```text
Previous Phase Accepted

Previous Phase Tests Passing

Previous Phase Deliverables Produced
```

---

## Rule

If any condition fails:

```text
Do Not Start Next Phase
```

---

# 11. Definition Of Done

A phase is complete only when all required conditions are satisfied.

---

## Mandatory Conditions

```text
All Features Implemented

All Tests Passing

All Deliverables Produced

Validation Completed
```

---

## Rule

Compilation alone is not sufficient.

---

# 12. Completion Validation

Before closing a phase, validate:

```text
Goals

Features

Deliverables

Completion Criteria
```

against:

```text
backend-bootstrap-plan-v1.0.md
```

---

## Failure Rule

If any item is incomplete:

```text
Phase Remains Open
```

---

# 13. Phase Completion Report

Every completed phase must produce a completion report.

---

## Required Format

```text
PHASE COMPLETION REPORT

Phase Number:

Phase Name:

Implemented Features:

Tests:

Deliverables:

Known Limitations:

Result:
PASS / FAIL
```

---

## Purpose

The report becomes the official handoff artifact for the next phase.

---

# 14. Implementation Requests

Every implementation request must be classified.

---

## Valid Categories

```text
New Feature

Bug Fix

Refactor

Testing

Documentation
```

---

## Rule

Unclassified work should not begin.

---

# 15. Multi-File Changes

Large changes must be decomposed.

---

## Rule

Prefer:

```text
Several Small Reviews
```

over:

```text
Massive Unreviewable Changes
```

---

## Principle

Reviewability is a feature.

---

# 16. Documentation Synchronization

Implementation must remain aligned with frozen documents.

---

## Required Validation

Validate against:

```text
backend-project-rules.md

backend-master-spec-v1.0.md

backend-domain-model-v1.0.md

database-design-v1.0.md

backend-bootstrap-plan-v1.0.md
```

before introducing structural changes.

---

# 17. Emergency Exception Rule

Critical fixes may bypass normal phase sequencing.

---

## Allowed Cases

Only:

```text
Security Vulnerabilities

Data Integrity Issues

Production Blocking Defects
```

---

## Restrictions

The fix must:

```text
Be minimal

Target the specific issue

Avoid unrelated refactoring
```

---

## Rule

Emergency fixes do not authorize additional scope expansion.

---

# 18. Architectural Escalation Rule

If implementation reveals a contradiction between frozen documents:

```text
STOP IMPLEMENTATION
```

---

## Required Action

Raise:

```text
Architecture Review
```

---

## Forbidden

Do not:

```text
Interpret

Guess

Invent
```

architectural resolutions.

---

# 19. Change Request Rule

Frozen decisions may only be modified through a formal change process.

---

## Required Inputs

```text
Requested Change

Reason

Impact Analysis

Affected Documents
```

---

## Examples

```text
Replace Taskiq

Move Search To Phase 5

Change Authentication Strategy
```

---

## Rule

No frozen document may be modified without an approved change request.

---

# 20. Phase Execution Principles

When execution decisions are ambiguous:

1. Follow the Bootstrap Plan.
2. Prefer smaller increments.
3. Prefer explicit validation.
4. Prefer phase discipline over speed.
5. Prefer reviewable changes.
6. Prefer consistency over convenience.
7. Stop on misalignment.

---

# 21. Core Rule

The most important rule in this document:

```text
Implement Current Phase Only.
```

Everything else exists to enforce that rule.
