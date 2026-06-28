# ADR-012 — Product-Driven Architecture

**Status:** Accepted

**Date:** 2026-06-26

**Decision Makers:** CMD Portfolio Engineering

---

# Context

CMD Portfolio was originally designed with a strong emphasis on extensibility and future capabilities.

As the project evolved, several domains, infrastructure components, abstractions, and architectural patterns were introduced to support possible future requirements rather than actual product needs.

Examples included:

* Capability Explorer
* Architecture Explorer
* AI Showcase
* Technology Ecosystem
* Scheduled publication infrastructure
* AI provider abstractions
* Observability provider abstractions
* Background job infrastructure

Most of these ideas were technically sound.

However, many were never adopted by the product itself.

As the product matured, it became clear that maintaining speculative architecture introduced permanent complexity without delivering proportional value.

This ADR formalizes a new architectural direction.

---

# Decision

CMD Portfolio will be developed using a **Product-Driven Architecture** philosophy.

Architecture exists to serve the current product.

It should not anticipate hypothetical future requirements without concrete evidence that those requirements exist.

The simplest solution that fully satisfies the product is preferred over a more flexible solution designed for unknown future scenarios.

---

# Principles

## 1. The Product Defines the Architecture

The architecture must evolve from real product requirements.

Never design infrastructure solely because it might become useful in the future.

---

## 2. Every Abstraction Must Pay Rent

Every abstraction introduces permanent maintenance cost.

Interfaces, providers, coordinators, factories, adapters, and services must provide measurable value today.

If an abstraction does not reduce current complexity or enable an existing requirement, it should not exist.

---

## 3. Prefer Data Over Infrastructure

Before introducing infrastructure such as:

* queues
* schedulers
* workers
* background jobs
* distributed systems

ask:

> Can this problem be solved by the database or within the request lifecycle?

If the answer is yes, prefer the simpler solution.

---

## 4. Domains Are Long-Lived

Business domains represent the product.

Infrastructure represents implementation.

Protect business domains.

Question infrastructure.

---

## 5. Future Requirements Are Not Current Requirements

Potential future capabilities must not justify present complexity.

When future requirements become real, the architecture can evolve naturally.

---

## 6. Operational Simplicity Is A Feature

Reducing operational complexity is considered a product improvement.

Running additional services requires explicit justification.

Every additional process increases deployment, monitoring, debugging, documentation, and maintenance costs.

---

## 7. Minimize Permanent Complexity

Complexity is acceptable only when it solves a recurring product problem.

Avoid speculative flexibility.

Favor explicit, understandable implementations.

---

## 8. Prefer Evolution Over Prediction

Architecture should evolve alongside the product.

Avoid predicting distant requirements.

Refactor when reality changes instead of designing for unknown possibilities.


Implementation size is never evidence of product value.

Existing code, endpoints, tests, schemas, or database tables cannot be used as justification for preserving a domain. They only represent migration cost.

---

# Architectural Review Questions

Before introducing any significant architectural change, answer the following questions.

## Product Alignment

* What product requirement does this solve today?
* Would users notice if this did not exist?

---

## Simplicity

* Can the same result be achieved with a simpler implementation?
* Does this introduce new operational infrastructure?

---

## Abstractions

* Why does this abstraction exist?
* Does it have multiple realistic implementations?
* Would we implement this abstraction again if starting today?

---

## Operational Cost

* What services must now be deployed?
* What additional monitoring is required?
* What additional documentation is required?
* What additional tests are required?

---

## Longevity

* Is this solving an actual product problem?
* Or is it solving a hypothetical future problem?

---

# The Hemingway Rule

> Keep only the truest code that the product needs.

Every module, abstraction, dependency, and service should be able to answer one question:

**"What problem in today's product do you solve?"**

If that answer cannot be clearly articulated, the component should be reviewed.

---

# Consequences

Following this ADR may lead to:

* Removal of speculative infrastructure.
* Elimination of unused abstractions.
* Smaller deployment footprint.
* Lower operational cost.
* Easier onboarding.
* Higher architectural clarity.

The architecture may become less generalized.

This is considered an acceptable trade-off when it better reflects the actual product.

Future requirements may introduce new abstractions when justified by real product evolution rather than anticipation.
