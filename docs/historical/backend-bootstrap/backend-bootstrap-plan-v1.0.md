> ⚠️ Historical Document
>
> This document describes the original architecture used during
> the bootstrap phase.
>
> It is no longer considered authoritative.
>
> Current architectural decisions are defined by:
>
> - ADR-012
> - ...

# Backend Bootstrap Plan v1.0

**Status:** Accepted

## Purpose

This document defines the implementation roadmap for the CMD Portfolio Backend.

It establishes:

* Phase ordering
* Phase goals
* Deliverables
* Dependencies
* Completion criteria
* Validation requirements

This document is the implementation source of truth.

---

# Bootstrap Rules

## Rule 1 — Phase Order Is Mandatory

Phases must be executed sequentially.

A phase cannot begin until the previous phase is accepted.

---

## Rule 2 — Stop On Phase Mismatch

Before implementation begins, validate:

```text id="j1s0xy"
Phase Number
Phase Name
Goals
Scope
Deliverables
```

against this document.

Any mismatch must stop implementation.

---

## Rule 3 — Architecture Compliance

Every phase must comply with:

```text id="n9czzj"
backend-project-rules.md

backend-master-spec-v1.0.md

backend-domain-model-v1.0.md

database-design-v1.0.md
```

---

## Rule 4 — Testing Is Mandatory

Every phase must include:

```text id="bx3f0h"
Unit Tests

Integration Tests
```

for newly introduced functionality.

Testing is not deferred to the end.

---

## Rule 5 — Public/Admin Separation

The API must maintain:

```text id="x9e0y7"
/api/v1/public/*

/api/v1/admin/*
```

throughout all phases.

---

# Phase 1 — Foundation

**Estimated Duration:** 2–3 Days

## Goals

Establish backend foundations and development environment.

## Features

### Runtime & Framework

* Python 3.13
* uv
* FastAPI

### Configuration

* Settings Management
* Environment Configuration
* Secrets Management

### Persistence

* PostgreSQL Integration
* SQLAlchemy Async
* Alembic

### Infrastructure

* Redis Integration
* Taskiq Integration

### Logging

* Structured Logging Baseline

### Operations

* Health Endpoints
* Docker Development Environment

### CI/CD

* GitHub Actions
* Ruff
* Formatting Validation
* Test Execution
* Migration Validation

## Deliverables

* Application boots successfully
* PostgreSQL connectivity verified
* Redis connectivity verified
* Taskiq connectivity verified
* Docker Compose operational
* CI pipeline operational

## Completion Criteria

* Backend starts successfully
* Health endpoints operational
* Database migrations operational
* Local development environment reproducible
* CI pipeline passing

---

# Phase 2 — Identity & Security

**Estimated Duration:** 2–3 Days

## Goals

Implement authentication and authorization foundation.

## Features

### Identity

* User Aggregate
* Session Aggregate

### Authentication

* JWT Authentication
* Ed25519 Signing
* Refresh Token Rotation
* Session Revocation

### Authorization

* RBAC
* Role Enforcement

### Endpoints

* Login
* Logout
* Current User Endpoint

## Deliverables

* Authentication operational
* Authorization operational
* Session lifecycle operational

## Completion Criteria

* Login works
* Logout works
* Refresh flow works
* Revoked sessions cannot be reused
* Role-based authorization verified

---

# Phase 3 — Shared Infrastructure

**Estimated Duration:** 2–3 Days

## Goals

Implement reusable infrastructure capabilities.

## Features

### Media

* MediaAsset Aggregate
* Storage Port
* S3-Compatible Storage Contract
* MinIO Adapter

### Shared Services

* Slug Service
* Domain Event Foundation

### Persistence Infrastructure

* Repository Interfaces
* Unit of Work
* Transaction Boundaries

### Shared Patterns

* Shared Repository Patterns
* Shared Query Patterns

## Deliverables

* Media management operational
* Storage abstraction operational
* Shared infrastructure reusable

## Completion Criteria

* File upload works
* File retrieval works
* Slug generation works
* Repository contracts validated
* Unit of Work validated

---

# Phase 4 — Portfolio Content

**Estimated Duration:** 3–4 Days

## Goals

Implement portfolio-related content domains.

## Features

### Technology

* Technology CRUD
* Technology Assignment
* Technology Ordering

### Projects

* Project CRUD
* Project Publication
* Project Metrics
* Project Links
* Featured Projects
* Related Projects

### Experience

* Experience CRUD
* Experience Ordering

### Certifications

* Certification CRUD
* Certification Management

### Services

* Service CRUD
* Service Ordering

### Search Preparation

* Project Search Vector Generation

## Deliverables

* Portfolio management operational
* Technology relationships operational

## Completion Criteria

* Portfolio content manageable through Admin API
* Technology relationships validated
* Search vectors generated correctly

---

# Phase 5 — Publishing Platform

**Estimated Duration:** 3–4 Days

## Goals

Implement editorial content platform.

## Features

### Blog

* Blog CRUD
* Categories
* Tags
* Featured Posts
* Related Posts

### Architecture

* Architecture CRUD
* Featured Content
* Related Content

### AI Showcase

* AI Showcase CRUD
* Featured Content
* Related Content

### Publication Workflow

* Draft
* Published
* Archived

### Search Preparation

* Blog Search Vector Generation
* Architecture Search Vector Generation
* AI Search Vector Generation

## Deliverables

* Editorial platform operational
* Publication workflow operational

## Completion Criteria

* Content publishing works
* Content archiving works
* Search vectors generated correctly

---

# Phase 6 — Configuration

**Estimated Duration:** 1 Day

## Goals

Implement configurable platform settings.

## Features

### Site Settings

* Branding
* Global SEO
* Site Metadata

### Home Configuration

* Hero Content
* Primary CTA
* Secondary CTA
* Featured Content Limits

## Deliverables

* Configuration management operational

## Completion Criteria

* Settings editable through Admin API
* Public endpoints consume configuration correctly

---

# Phase 7 — Discovery & Search

**Estimated Duration:** 2 Days

## Goals

Implement search and content discovery.

## Features

### Search

* PostgreSQL Full Text Search
* Ranking
* Filtering
* Pagination

### Discovery

* Related Content Resolver
* Similar Content Resolver
* Discovery APIs

### Public Search APIs

* Project Search
* Blog Search
* Architecture Search
* AI Search

## Deliverables

* Search operational
* Discovery operational

## Completion Criteria

* Search returns ranked results
* Related content works
* Discovery endpoints validated

---

# Phase 8 — Observability

**Estimated Duration:** 1–2 Days

## Goals

Expand baseline logging into a complete observability stack.

## Features

### Logging

* Structured Logging Enhancement
* Correlation IDs

### Tracing

* OpenTelemetry

### Error Tracking

* Sentry Integration

### Metrics

* Application Metrics
* Endpoint Metrics

## Deliverables

* Observability stack operational

## Completion Criteria

* Errors visible in monitoring
* Traces generated correctly
* Metrics exposed correctly

---

# Phase 9 — AI Foundation

**Estimated Duration:** 2 Days

## Goals

Implement optional AI architecture.

## Features

### AI Contracts

* AIProvider
* EmbeddingProvider
* EvaluationProvider
* VectorStoreProvider

### Modes

* Disabled Mode
* Mock Mode
* Local Mode
* Cloud Mode

### Mock Infrastructure

* Cost-Free Operation
* Development Mode Support

## Deliverables

* AI architecture operational
* No-cost operation validated

## Completion Criteria

* Backend runs without AI providers
* Mock mode works
* Provider abstraction validated

---

# Phase 10 — Background Processing

**Estimated Duration:** 1–2 Days

## Goals

Implement asynchronous workflows.

## Features

### Taskiq

* Worker Configuration
* Job Infrastructure

### Publication Scheduler

* Scheduled Publishing
* Publish-at Processing

### Async Processing

* Background Jobs
* Retry Policies

## Deliverables

* Job processing operational

## Completion Criteria

* Scheduled publishing works
* Background tasks execute successfully
* Retry behavior validated

---

# Phase 11 — Testing & Quality

**Estimated Duration:** 2–3 Days

## Goals

Expand quality coverage and validate system behavior.

## Features

### Unit Testing

* Domain Tests
* Service Tests

### Integration Testing

* API Testing
* Repository Testing

### Infrastructure Testing

* PostgreSQL
* Redis
* Storage

### Security Testing

* Authentication
* Authorization
* Session Handling

### Testcontainers

* End-to-End Environment Validation

## Deliverables

* Critical domain flows covered
* Critical API flows covered
* Critical security flows covered

## Completion Criteria

* Critical domain flows passing
* Critical API flows passing
* Critical security flows passing
* Integration suite passing
* Testcontainers suite passing

---

# Phase 12 — Hardening & Release

**Estimated Duration:** 1–2 Days

## Goals

Prepare release candidate.

## Features

### Security Review

* OWASP Review
* Dependency Audit

### Performance Review

* Query Review
* Index Review
* Search Review

### Operational Review

* Docker Review
* Configuration Review

### Documentation Review

* Setup Documentation
* Operational Documentation

## Deliverables

* Release Candidate
* Production Deployment Package

## Completion Criteria

* Security review completed
* Performance review completed
* Documentation complete
* Release candidate approved

---

# Implementation Sequence Summary

```text id="v6r0yi"
Phase 1  Foundation

Phase 2  Identity & Security

Phase 3  Shared Infrastructure

Phase 4  Portfolio Content

Phase 5  Publishing Platform

Phase 6  Configuration

Phase 7  Discovery & Search

Phase 8  Observability

Phase 9  AI Foundation

Phase 10 Background Processing

Phase 11 Testing & Quality

Phase 12 Hardening & Release
```

---

# Acceptance Criteria

The bootstrap process is considered complete when:

```text id="g0nfd4"
All 12 phases accepted

All domain aggregates implemented

All database objects implemented

All public APIs implemented

All admin APIs implemented

Authentication operational

Search operational

Observability operational

Background processing operational

AI architecture operational

Release candidate approved
```
