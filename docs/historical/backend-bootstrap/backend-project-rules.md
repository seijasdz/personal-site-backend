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
# Backend Project Rules v1.0

## Purpose

This document defines the mandatory implementation rules for the CMD Portfolio Backend.

It is the primary implementation authority for the backend and serves as the technical constitution of the project.

This document defines:

* Architecture rules
* Module boundaries
* Dependency rules
* Persistence rules
* API rules
* Security rules
* Testing rules
* AI integration rules
* Implementation discipline

All implementation phases must comply with this document.

Any conflict between implementation and these rules must be resolved before development proceeds.

---

# 1. Core Architecture Rules

## Architecture Style

The backend shall use:

* Modular Monolith
* Vertical Slice Architecture
* Ports & Adapters
* CQRS Lite

The backend is the single source of truth for all business logic.

The frontend must never implement business rules.

---

## Architectural Principles

The system must follow:

* Separation of Concerns
* Dependency Inversion
* Explicit Boundaries
* Infrastructure Independence
* Composition over Coupling
* High Cohesion
* Low Coupling

---

## Design Goals

Primary goals:

* Maintainability
* Testability
* Security
* Scalability
* Operational Simplicity

Secondary goals:

* Future AI extensibility
* Future RAG extensibility
* Future provider replacement

---

## Runtime

Official runtime:

* Python 3.13
* FastAPI
* uv

Package management must use uv exclusively.

Forbidden:

* pip
* pipenv
* poetry

for dependency management.

---

## Configuration

Configuration must use:

* Pydantic Settings v2

Environment variables must be mapped into typed configuration objects.

Forbidden:

```python
os.getenv(...)
```

scattered throughout the codebase.

Configuration access must be centralized.

---

## Time Handling Rules

All persisted timestamps must use UTC.

Timezone-aware datetimes are mandatory.

Forbidden:

```python
datetime.now()
```

Required:

```python
datetime.now(UTC)
```

The database and application must operate in UTC.

---

# 2. Repository Structure

Official repository structure:

```text
src/

├── core/
├── shared/
├── modules/
├── infra/
└── main.py
```

---

## core/

Contains platform-level concerns:

```text
core/

config/
security/
database/
observability/
exceptions/
pagination/
```
---

### core/database/

Contains cross-cutting database concepts shared across the application.

Examples:

- Unit Of Work contracts
- Database-related exceptions
- Pagination primitives
- Transaction abstractions

Must NOT contain:

- SQLAlchemy
- Database engines
- Session factories
- PostgreSQL implementations
- Infrastructure wiring

Infrastructure persistence implementations belong in:

infra/database/

---

## shared/

Contains cross-module concepts.

Must remain extremely small.

See Shared Kernel Rules.

---

## modules/

Contains all business capabilities.

Each module is a vertical slice.

---

## infra/

Contains platform integrations that are not owned by a business module.

Examples:

* logging bootstrap
* telemetry bootstrap
* dependency wiring
* provider registration

---

# 3. Module Rules

Every business capability must live inside a module.

Allowed modules:

* auth
* media
* technologies
* projects
* blog
* experience
* certifications
* configuration

No new module may be created without architectural review.

---

# 4. Shared Kernel Rules

The shared package exists for concepts that are reused across multiple modules.

Allowed:

* Shared Value Objects
* Shared Enums
* Shared Exceptions
* Shared Result Types
* Shared Utilities

Examples:

* SeoMeta
* Visibility
* Slug
* Reference
* DiagramAsset
* ObservabilityMetric

Forbidden:

* Aggregate Roots
* Use Cases
* Repositories
* Business Services
* Module DTOs

Rule:

> shared is not a dumping ground.

Any addition requires architectural justification.

---

# 5. Vertical Slice Structure

Every module must follow:

```text
modules/<module_name>/

domain/
application/
infrastructure/
presentation/
```

---

# 6. Domain Layer Rules

Structure:

```text
domain/

entities/
value_objects/
services/
events/
repositories/
specifications/
```

---

## Domain Contains

* Entities
* Value Objects
* Domain Services
* Domain Events
* Repository Contracts
* Specifications

---

## Domain Must Not Depend On

* FastAPI
* SQLAlchemy
* Redis
* Taskiq
* S3
* OpenTelemetry
* Vendor SDKs
* HTTP
* JSON Responses

---

## Entity Rules

Entities may contain:

* Business invariants
* Business rules
* State transitions

Example:

```python
project.publish()
```

Allowed.

Example:

```python
project.save()
```

Forbidden.

Persistence is not domain logic.

---

## Domain Service Rules

Allowed:

* SlugService
* ReadingTimeCalculator
* RelatedContentResolver
* PublicationScheduler

Forbidden:

* ProjectService
* BlogService
* Generic God Services

Domain services must represent explicit domain concepts.

---

## Domain Events

Domain may emit internal events.

Examples:

* ProjectPublishedEvent
* BlogPostPublishedEvent
* MediaUploadedEvent
* ContactRequestReceivedEvent

Rules:

* Internal only
* Not integration events
* No infrastructure dependencies

The system remains a Modular Monolith.

---

# 7. Application Layer Rules

Structure:

```text
application/

commands/
queries/
dto/
use_cases/
mappers/
contracts/
```

---

## Application Contains

* Commands
* Queries
* Use Cases
* DTOs
* Mappers
* Published Contracts

---

## CQRS Lite Rules

Every operation must be either:

* Command
* Query

### Commands

Commands:

* Change state
* Execute business rules
* May emit domain events

Examples:

* CreateProjectCommand
* PublishProjectCommand
* ArchiveProjectCommand

### Queries

Queries:

* Read state
* Never mutate state

Queries may return:

* DTOs
* Read Models
* Projections

Queries are not required to return aggregates.

Example:

```text
ProjectSummary
```

is a Query Model.

---

## Use Case Rules

Every business operation must have a dedicated use case.

Examples:

* CreateProjectUseCase
* PublishProjectUseCase
* SearchProjectsUseCase

Use Cases orchestrate domain behavior.

Use Cases own transaction boundaries.

---

## DTO Strategy

API Contracts

≠

Application DTOs

≠

Domain Entities

Must remain separate.

Example:

```text
CreateProjectRequest

CreateProjectCommand

Project

ProjectResponse
```

These are four distinct concepts.

---

# 8. Dependency Rules

Allowed direction:

```text
Presentation
    ↓
Application
    ↓
Domain
```

Infrastructure may depend on:

```text
Infrastructure
    ↓
Application

Infrastructure
    ↓
Domain
```

Forbidden:

* Domain → Infrastructure
* Domain → FastAPI
* Domain → SQLAlchemy
* Application → FastAPI
* Application → SQLAlchemy

---

## Cross Module Rules

Modules may not import each other directly.

Allowed communication:

* Shared Kernel
* Explicit Ports
* Published Contracts

Modules may expose:

```text
application/contracts/
```

Examples:

* ProjectSummaryContract
* TechnologyReferenceContract

Modules must never consume internal entities, repositories, or use cases from another module.

---

# 9. Persistence Rules

Official stack:

* PostgreSQL 17+
* SQLAlchemy Async
* Alembic

## ORM Rules

ORM models belong exclusively to Infrastructure.

Business logic is forbidden inside ORM models.

ORM models must never cross module boundaries.

ORM models must never be exposed by APIs.

---

## Repository Rules

Repository contracts belong to Domain.

Repository implementations belong to Infrastructure.

Repositories may return:

* Domain Entities
* Query Projections

Repositories must never expose ORM models.

---

## Transaction Boundaries

Rule:

> One Use Case = One Transaction Boundary

Repositories must never commit transactions.

Use Cases own transaction boundaries.

---

## Unit Of Work

The application layer must use a UnitOfWork abstraction.

Responsibilities:

* Transaction lifecycle
* Commit
* Rollback

SQLAlchemy Session must never leak into Domain.

---

## Migration Rules

All schema changes must go through Alembic.

Manual schema modifications are forbidden.

---

# 10. API Rules

Base prefix:

```text
/api/v1
```

Mandatory.

---

## REST Conventions

Collections:

```http
GET    /api/v1/projects
POST   /api/v1/projects
```

Single resource:

```http
GET    /api/v1/projects/{id}
PATCH  /api/v1/projects/{id}
DELETE /api/v1/projects/{id}
```

Actions:

```http
POST /api/v1/projects/{id}/publish
POST /api/v1/projects/{id}/archive
```

Forbidden:

```http
POST /api/v1/publish-project
```

---

## Request Models

All requests must use Pydantic v2 models.

Anonymous dictionaries are forbidden.

---

## Response Models

All responses must use Pydantic v2 models.

Anonymous dictionaries are forbidden.

---

## Pagination Contract

```json
{
  "items": [],
  "page": 1,
  "page_size": 20,
  "total": 150,
  "pages": 8
}
```

Must be reused across all paginated endpoints.

---

# 11. Dependency Injection Rules

Dependency injection is mandatory.

Routers must never instantiate:

```python
ProjectRepository()
CreateProjectUseCase()
StorageProvider()
```

directly.

All dependency wiring must occur through:

```text
presentation/dependencies/
```

Use Cases must be resolved through dependency injection.

---

# 12. Search Rules

The backend owns:

* Search
* Filtering
* Sorting
* Pagination

Frontend may only provide parameters.

Official strategy:

* PostgreSQL Full Text Search

Search logic must never be duplicated in the frontend.

---

# 13. Media Rules

MediaAsset is an Aggregate Root.

Persisted:

* storage_path
* filename
* mime_type
* size

Derived:

* url
* thumbnail_url

Consumers reference MediaAsset by identity.

Direct storage URLs must not be persisted inside business aggregates.

---

# 14. Security Rules

Authentication:

* JWT Ed25519

Password Hashing:

* Argon2id

Authorization:

* RBAC

Session Strategy:

* Refresh Rotation
* Session Revocation

---

## OWASP Compliance

The system must be designed against:

* Broken Access Control
* Cryptographic Failures
* Injection
* Security Misconfiguration
* Vulnerable Components
* Authentication Failures
* SSRF
* Logging Failures

---

## Rate Limiting

Mandatory.

Protected endpoints:

* Authentication
* Refresh
* Contact
* Search

Implementation belongs to Infrastructure.

Domain must remain unaware of rate limiting.

---

# 15. Redis Rules

Redis is Infrastructure.

Redis is never a source of truth.

The application must remain operational if Redis becomes unavailable.

Allowed uses:

* Caching
* Rate Limiting
* Temporary State

Forbidden:

* Business ownership
* Primary persistence

---

# 16. Object Storage Rules

Storage access must be abstracted.

Domain and Application layers must not depend on:

* S3
* MinIO
* Cloudflare R2
* Vendor SDKs

Storage providers must be replaceable.

---

# 17. Background Job Rules

Background processing must be accessed through provider abstractions.

Initial implementation:

* Taskiq

Rules:

* Application must not depend directly on Taskiq
* Providers must be replaceable
* Jobs are infrastructure concerns

Examples:

* PublicationScheduler
* Media Processing
* Future AI Pipelines

---

# 18. Naming Conventions

## Files

All filenames must use:

```text
snake_case.py
```

## Classes

All classes must use:

```text
PascalCase
```

## Functions

All functions must use:

```text
snake_case
```

## Variables

All variables must use:

```text
snake_case
```

## Constants

All constants must use:

```text
UPPER_CASE
```

## API Paths

API paths must use:

```text
kebab-case
```

Example:

```text
/related-content
```

Forbidden:

```text
/relatedContent
```

---

# 19. Error Handling Rules

Error hierarchy:

```text
DomainError

ApplicationError

InfrastructureError
```

Presentation layer maps errors to HTTP responses.

Examples:

* 404
* 409
* 422
* 500

Error mapping must remain centralized.

---

# 20. Observability Rules

Logging:

* Structured Logging

Tracing:

* OpenTelemetry

Monitoring:

* Metrics

Error Tracking:

* Sentry

Observability must be enabled at platform level.

---

# 21. Testing Rules

Testing pyramid:

* Unit Tests
* Integration Tests
* Contract Tests
* E2E Tests

Framework:

* pytest

Integration tests should use:

* Testcontainers

Critical business logic must have unit coverage.

---

# 22. AI Rules

AI capabilities are optional.

The platform must operate correctly without AI providers.

## Supported Modes

```text
AI_MODE=disabled
AI_MODE=mock
AI_MODE=local
AI_MODE=cloud
```

Default:

```text
AI_MODE=disabled
```

---

## Provider Abstractions

Required ports:

* AIProvider
* EmbeddingProvider
* EvaluationProvider
* VectorStoreProvider

---

## Required Implementations

Required:

* NoOp
* Mock

Cloud providers are optional.

---

## Vendor Independence

Domain and Application layers must never depend directly on:

* OpenAI SDK
* Anthropic SDK
* Gemini SDK
* Ollama SDK

All integrations must be implemented through adapters.

---

## AI Cost Independence

The platform must remain fully operational when:

* No AI providers exist
* No API keys exist
* No vector database exists

AI capabilities are enhancements, not dependencies.

Core platform features must continue operating normally.

---

## Future AI Readiness

The platform must support future:

* RAG
* Agents
* Evaluations
* Embeddings
* Semantic Search

without requiring architectural rewrites.

---

# 23. Scope Discipline

Implementation may only use:

* Current Phase
* Current Deliverables
* Current Rules

Forbidden:

* Pulling scope from future phases
* Implementing future features early
* Expanding deliverables without approval

Rule:

> Phase N implements Phase N.

Nothing else.

---

# 24. Phase Alignment Rules

Before implementing any bootstrap phase validate:

* Phase Number
* Phase Name
* Goals
* Features
* Deliverables

Any mismatch must stop implementation.

The bootstrap plan is the source of truth.

Implementation must never pull scope from future phases.

---

# 25. Source Of Truth Hierarchy

Priority order:

1. backend-project-rules.md
2. backend-master-spec-v1.0.md
3. backend-domain-model-v1.0.md
4. database-design-v1.0.md
5. backend-bootstrap-plan-v1.0.md

Frontend alignment reference:

```text
docs/frontend-master-spec-v1.2.md
```

remains the source of truth for frontend contracts and content structures.

Conflicts must be resolved before implementation proceeds.
