# frontend-domain-model-v1.0.md

## Status

Accepted

---

# 1. Purpose

This document defines the frontend modeling strategy for the CMD Portfolio Frontend.

It establishes:

- Frontend Domain Principles
- Model Hierarchy
- Backend Mapping Rules
- Query Models
- View Models
- Visualization Models
- Transformation Rules
- Ownership Boundaries

This document is the authoritative source of truth for frontend data modeling.

---

# 2. Frontend Domain Principles

The frontend does not own business domain logic.

The frontend exists to:

- retrieve data
- transform data
- visualize data
- present data
- navigate data

The frontend must not recreate the backend domain model.

---

## Backend Domain Authority

The backend domain model remains authoritative.

Frontend models must derive from backend contracts.

The frontend adapts to backend concepts.

Never the reverse.

---

## Presentation-Oriented Modeling

Frontend models exist to support:

- rendering
- navigation
- accessibility
- interaction
- visualization

They do not exist to represent business ownership.

---

# 3. Model Hierarchy

The official frontend model hierarchy is:

```text
Backend Contract
        ↓
Query Model
        ↓
View Model
        ↓
Visualization Model
        ↓
UI Component
```

All frontend data modeling must follow this hierarchy.

---

# 4. Model Categories

## Query Models

Represent data retrieval requirements.

Responsibilities:

- filters
- pagination
- sorting
- search parameters

Query Models communicate with repositories.

---

## View Models

Represent normalized presentation data.

Responsibilities:

- rendering
- navigation
- content presentation

View Models are the canonical frontend model.

---

## Visualization Models

Represent specific visual experiences.

Responsibilities:

- graph nodes
- timeline entries
- relationship maps
- capability maps

Visualization Models derive from View Models.

---

# 5. Canonical View Model Rule

Each backend domain should map to one canonical frontend View Model.

Example:

```text
Backend Project
        ↓
ProjectViewModel
```

---

Visualization-specific models derive from the View Model.

Example:

```text
ProjectViewModel
        ↓
ProjectTimelineModel

ProjectGraphModel

ProjectCardModel
```

Never derive multiple visualization models directly from backend DTOs.

---

# 6. Query Model Rules

Query Models may contain:

- filters
- pagination
- sorting
- search values

Example:

```typescript
ProjectQueryModel
```

```typescript
{
  search?: string;
  featured?: boolean;
  page?: number;
  pageSize?: number;
}
```

---

## Query Model Restrictions

Query Models must not contain:

- UI state
- animation state
- visual preferences

---

# 7. View Model Rules

View Models are the primary frontend representation.

Responsibilities:

- content normalization
- rendering support
- navigation support

---

## View Model Stability Principle

View Models should remain relatively stable.

Visual redesigns should not require View Model redesigns.

---

## View Model Independence

View Models must not contain:

- animation behavior
- graph coordinates
- visual styling
- component state

---

# 8. Visualization Model Rules

Visualization Models exist only to support visual experiences.

Examples:

```text
Timeline
Graph
Relationship Map
Capability Map
Architecture Diagram
```

---

## Visualization Model Principle

Visualization Models are disposable.

They may be replaced without changing:

- backend contracts
- repositories
- View Models

---

## Visualization Model Scope

Visualization Models may contain:

- node positions
- graph relationships
- timeline ordering
- visual grouping

---

## Visualization Model Restrictions

Visualization Models must not:

- redefine business rules
- redefine backend relationships
- own backend data

---

# 9. Backend Contract Mapping Rules

Backend contracts are authoritative.

The frontend may transform contracts.

The frontend may not reinterpret domain meaning.

---

## Mapping Flow

Example:

```text
Backend Response
        ↓
DTO
        ↓
View Model
        ↓
Visualization Model
```

---

## Transformation Responsibility

Transformations belong in:

```text
services/
repositories/
mappers/
```

Not inside components.

---

# 10. Shared Models

Shared models may be reused across domains.

Examples:

```typescript
SeoViewModel
```

```typescript
MediaViewModel
```

```typescript
PaginationViewModel
```

```typescript
RelatedContentViewModel
```

---

## Shared Model Requirements

Shared models must remain:

- domain-neutral
- presentation-focused
- reusable

---

# 11. Domain View Models

The following canonical View Models are expected.

---

## ProjectViewModel

Derived from:

```text
Project
```

Responsibilities:

- project presentation
- navigation
- visualization input

---

## BlogPostViewModel

Derived from:

```text
BlogPost
```

Responsibilities:

- article presentation
- reading experience
- discovery

---

## ArchitectureViewModel

Derived from:

```text
ArchitectureEntry
```

Responsibilities:

- architecture content
- architecture navigation
- architecture visualization

---

## AiShowcaseViewModel

Derived from:

```text
AiShowcaseEntry
```

Responsibilities:

- showcase presentation
- AI experience rendering

---

## TechnologyViewModel

Derived from:

```text
Technology
```

Responsibilities:

- technology presentation
- ecosystem visualization
- relationship mapping

---

## ExperienceViewModel

Derived from:

```text
ExperienceEntry
```

Responsibilities:

- timeline generation
- experience presentation

---

## CertificationViewModel

Derived from:

```text
Certification
```

Responsibilities:

- credential presentation
- credential navigation

---

## ServiceViewModel

Derived from:

```text
Service
```

Responsibilities:

- service presentation
- capability presentation

---

## MediaViewModel

Derived from:

```text
MediaAsset
```

Responsibilities:

- image rendering
- media rendering
- accessibility metadata

---

## SiteSettingsViewModel

Derived from:

```text
SiteSettings
```

Responsibilities:

- branding
- global presentation settings

---

## HomeConfigViewModel

Derived from:

```text
HomeConfig
```

Responsibilities:

- homepage configuration
- hero configuration
- featured content configuration

---

# 12. Visualization Model Examples

## ProjectTimelineModel

Derived from:

```text
ProjectViewModel
```

Used by:

```text
Timeline Experiences
```

---

## ProjectGraphModel

Derived from:

```text
ProjectViewModel
```

Used by:

```text
Relationship Graphs
```

---

## TechnologyEcosystemModel

Derived from:

```text
TechnologyViewModel
```

Used by:

```text
Technology Ecosystem Visualization
```

---

## ExperienceTimelineModel

Derived from:

```text
ExperienceViewModel
```

Used by:

```text
Career Timeline Experiences
```

---

## ArchitectureDiagramModel

Derived from:

```text
ArchitectureViewModel
```

Used by:

```text
Architecture Visualizations
```

---

# 13. Model Ownership Rules

## Backend Owns

- Entities
- Aggregates
- Invariants
- Business Rules
- Domain Events
- Domain Services

---

## Frontend Owns

- Query Models
- View Models
- Visualization Models
- Presentation Transformations

---

# 14. Prohibited Modeling Practices

The following are prohibited:

- ProjectEntity
- BlogEntity
- TechnologyEntity
- Aggregate Roots
- Domain Services
- Domain Events
- Business Rule Engines
- Frontend Publication Rules
- Frontend Authorization Rules
- Frontend Search Rules
- Frontend Discovery Rules

These belong exclusively to the backend.

---

# 15. Future Evolution Rules

Future backend fields may be added.

View Models should support extension.

Visualization Models should remain replaceable.

The frontend architecture must support:

- new visualizations
- new relationships
- new metadata
- future backend capabilities

without requiring domain redesign.

---

# 16. Source Of Truth Hierarchy

Frontend model governance hierarchy:

1. docs/frontend-master-spec-v1.0.md
2. docs/frontend-project-rules-v1.0.md
3. docs/frontend-domain-model-v1.0.md
4. docs/frontend-bootstrap-plan-v1.0.md
5. docs/external/backend/*
6. implementation prompts

If conflicts exist:

Higher-priority documents win.