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
# Backend Master Specification v1.0

**Status:** Accepted

## Purpose

This document defines the architecture, responsibilities, constraints, and strategic direction of the CMD Portfolio Backend.

It serves as the architectural source of truth for the backend platform.

This document defines:

* System vision
* Architectural style
* Technology stack
* Security architecture
* Domain ownership
* Persistence architecture
* Search and discovery architecture
* Media architecture
* AI architecture
* Observability architecture
* Deployment architecture
* Scalability strategy
* Non-goals

Implementation details belong to:

* backend-project-rules.md
* backend-domain-model-v1.0.md
* database-design-v1.0.md
* backend-bootstrap-plan-v1.0.md

---

# 1. System Vision

The CMD Portfolio Backend is a production-grade backend platform designed to power a personal technical portfolio that demonstrates expertise in:

* Backend Engineering
* Cloud Architecture
* Distributed Systems
* AI Engineering
* Software Architecture
* Platform Engineering

The backend is not merely a content API.

The backend itself is a portfolio artifact and must demonstrate professional backend engineering practices.

The platform must balance:

* Architectural rigor
* Operational simplicity
* Maintainability
* Extensibility

The system must remain understandable and operable by a single engineer.

---

# 2. Strategic Objectives

The platform exists to:

* Serve public portfolio content
* Support administrative content management
* Demonstrate backend engineering capabilities
* Demonstrate architectural decision making
* Showcase AI-related engineering experience
* Support future platform evolution

The system must remain production-grade while avoiding unnecessary complexity.

---

# 3. Architectural Principles

The platform shall follow:

* Separation of Concerns
* Dependency Inversion
* Explicit Architectural Boundaries
* Infrastructure Independence
* Security by Default
* Operational Simplicity
* Testability
* Evolvability

The architecture prioritizes:

1. Maintainability
2. Testability
3. Security
4. Evolvability
5. Performance

before optimizing for scale.

---

# 4. Architecture Style

Official architecture:

* Modular Monolith
* Vertical Slice Architecture
* Ports & Adapters
* CQRS Lite

---

## Modular Monolith

Business capabilities are isolated into modules.

Examples:

* Auth
* Projects
* Blog
* Architecture
* AI
* Media
* Technologies
* Services
* Experience
* Certifications
* Communication
* Configuration

Each module owns its domain.

Modules communicate through:

* Published Contracts
* Ports
* Shared Kernel

Direct coupling is forbidden.

---

## Vertical Slice Architecture

Business capabilities are the primary unit of organization.

Features are organized around business domains rather than technical layers.

---

## Ports & Adapters

External dependencies must be abstracted.

Examples:

* Object Storage
* Redis
* AI Providers
* Email Providers
* Background Jobs

Business logic must not depend on infrastructure implementations.

---

## CQRS Lite

Commands:

* Change state

Queries:

* Read state

The platform does not implement:

* Event Sourcing
* Full CQRS

---

# 5. Technology Stack

## Runtime

* Python 3.13
* FastAPI
* uv

Package management must use uv exclusively.

---

## Persistence

* PostgreSQL 17+
* SQLAlchemy Async
* Alembic

---

## Caching & Temporary State

* Redis

Redis is infrastructure.

Redis is never the source of truth.

---

## Background Processing

* Taskiq

Taskiq is accessed through provider abstractions.

---

## Testing

* pytest
* Testcontainers

---

## Observability

* structlog
* OpenTelemetry
* Sentry

---

# 6. Security Architecture

Security is a first-class concern.

---

## Authentication

Official strategy:

* JWT
* Ed25519 Signatures

---

## Password Security

Official strategy:

* Argon2id

---

## Authorization

RBAC.

Supported roles:

* superadmin
* admin
* editor

---

## Session Security

Required:

* Refresh Token Rotation
* Session Revocation
* Session Tracking
* Session Auditing

---

## Security Principles

The platform must follow:

* Least Privilege
* Secure Defaults
* Defense in Depth

---

## OWASP Compliance

The platform must be designed against:

* Broken Access Control
* Cryptographic Failures
* Injection
* Security Misconfiguration
* Vulnerable Components
* Authentication Failures
* SSRF
* Logging Failures

---

# 7. Domain Ownership

The backend owns all business logic.

The frontend owns presentation.

---

## Backend-Owned Capabilities

The backend owns:

* Authentication
* Authorization
* Publishing Logic
* Scheduling Logic
* Search
* Discovery
* Filtering
* Sorting
* Pagination
* Related Content Resolution
* Media Metadata
* AI Integrations
* Administrative Workflows

---

## Frontend Responsibilities

The frontend owns:

* Presentation
* Rendering
* User Interaction
* URL State

The frontend must not implement:

* Business rules
* Authorization rules
* Publication logic
* Search logic
* Discovery logic
* Related content algorithms

---

# 8. Persistence Architecture

Official database:

* PostgreSQL

Persistence strategy:

* Aggregate-Oriented
* UUIDv7 Identifiers
* Audit Fields
* JSONB Value Objects
* Soft Deletes where appropriate

---

## Database Ownership

The database belongs to the backend.

External systems must not write directly to backend tables.

All mutations must pass through backend use cases.

---

## Data Integrity

Business invariants must be enforced by the domain.

The database supports integrity but does not replace domain validation.

---

# 9. Search & Discovery Architecture

Official strategy:

* PostgreSQL Full Text Search

Search and discovery are owned entirely by the backend.

---

## Supported Capabilities

* Full Text Search
* Ranking
* Filtering
* Sorting
* Pagination
* Related Content Resolution

---

## Discovery Ownership

The backend owns:

* Search Logic
* Related Content Logic
* Similar Content Logic
* Content Discovery Logic

The frontend may only provide parameters and render results.

The frontend must never implement discovery algorithms.

---

## Search Evolution

Official search engine:

* PostgreSQL FTS

The platform intentionally avoids:

* Elasticsearch
* OpenSearch

unless future requirements justify them.

---

# 10. Media Architecture

Media is represented by the MediaAsset aggregate.

Media metadata is persisted.

Storage access is abstracted.

---

## Storage Strategy

The platform targets S3-compatible object storage.

Supported examples:

* MinIO
* AWS S3
* Cloudflare R2

The backend must not depend on a specific storage vendor.

---

## Media Ownership

Media consumers reference MediaAsset identities.

Direct storage URLs must not be persisted in business aggregates.

URLs are derived from storage providers.

---

# 11. AI Architecture

AI capabilities are optional.

The platform must remain fully operational without AI providers.

---

## Supported Modes

AI_MODE=disabled

AI_MODE=mock

AI_MODE=local

AI_MODE=cloud

Default:

AI_MODE=disabled

---

## Provider Architecture

Required abstractions:

* AIProvider
* EmbeddingProvider
* EvaluationProvider
* VectorStoreProvider

All implementations must be replaceable.

---

## Cost Independence

The platform must operate when:

* No AI providers exist
* No API keys exist
* No vector database exists

AI capabilities are enhancements.

They are not platform dependencies.

---

## Future AI Readiness

The architecture must support future:

* RAG Systems
* Agent Systems
* Evaluation Pipelines
* Semantic Search
* AI Assistants

without architectural rewrites.

---

# 12. Email Architecture

Email support is considered future-ready infrastructure.

Official abstraction:

* EmailProvider

Examples:

* SMTP
* Resend
* Amazon SES

---

## Current Scope

Email workflows are currently out of scope.

Examples:

* Password Reset
* Email Verification
* User Onboarding

may be implemented later.

The architecture should remain prepared for them.

---

# 13. Event Architecture

Domain Events are supported.

Events are internal to the monolith.

Examples:

* ProjectPublished
* BlogPostPublished
* MediaUploaded

---

## Internal Event Dispatching

The platform may use an Internal Event Bus abstraction.

The initial implementation may remain lightweight.

The architecture must not assume distributed messaging.

---

# 14. API Architecture

Official API style:

* REST

GraphQL is out of scope.

---

## API Contract Strategy

Official strategy:

* FastAPI Code-First

OpenAPI specifications are generated from code.

---

## API Ownership

The API exists for:

* Frontend consumption
* Administrative operations
* Future integrations

The API is not intended to be:

* A public developer platform
* An API marketplace
* An OAuth ecosystem

---

# 15. Observability Architecture

Observability is mandatory.

---

## Logging

* Structured Logging

---

## Tracing

* OpenTelemetry

---

## Monitoring

* Metrics

---

## Error Tracking

* Sentry

---

## Operational Visibility

The platform must support:

* Request Tracing
* Error Correlation
* Performance Diagnostics

---

# 16. Deployment Architecture

Official deployment philosophy:

* Container First

---

## Primary Deployment Target

* Docker Compose

---

## Secondary Deployment Target

* Kubernetes Compatible

The platform should not require Kubernetes.

---

## Operational Simplicity

Operational simplicity is preferred over infrastructure complexity.

The platform is expected to be operable by a single engineer.

---

# 17. Scalability Strategy

The platform is expected to operate as a single deployable unit.

---

## Scalability Priorities

Preferred order:

1. Vertical Scaling
2. Query Optimization
3. Caching
4. Background Processing

before considering service extraction.

---

## Future Evolution

The architecture should support future:

* Module Extraction
* Service Extraction
* Event-Driven Integrations

without requiring domain rewrites.

---

# 18. Non-Goals

The platform is not intended to be:

* A CMS Product
* A Multi-Tenant SaaS
* A Social Network
* A Microservice Ecosystem
* An AI-Dependent Platform
* A Public Developer Platform

---

## Explicitly Out Of Scope

* Multi-Tenancy
* Event Sourcing
* Distributed Transactions
* GraphQL
* Elasticsearch
* OpenSearch
* Mandatory AI Providers

---

# 19. Architectural Decision Summary

## Architecture

* Modular Monolith
* Vertical Slice Architecture
* Ports & Adapters
* CQRS Lite

---

## Runtime

* Python 3.13
* FastAPI
* uv

---

## Persistence

* PostgreSQL 17+
* SQLAlchemy Async
* Alembic
* UUIDv7

---

## Security

* Ed25519
* Argon2id
* RBAC
* Refresh Rotation

---

## Infrastructure

* Redis
* Taskiq
* OpenTelemetry
* Sentry

---

## Storage

* S3-Compatible Storage

---

## Search

* PostgreSQL Full Text Search
* Backend-Owned Discovery

---

## AI

* Optional
* Mockable
* Disableable
* Local-Capable
* Cloud-Capable
* Future RAG Ready

---

## Deployment

* Docker Compose First
* Kubernetes Compatible

---

## Ownership

* Backend owns business logic
* Backend owns persistence
* Frontend owns presentation
