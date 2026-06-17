# frontend-architecture-spec-v1.0.md

## Status

Accepted

---

# 1. Purpose

This document defines the application architecture for the CMD Portfolio Frontend.

It establishes:

- Application Structure
- Routing Strategy
- Feature Architecture
- Repository Architecture
- Query Architecture
- Mapping Architecture
- State Management Architecture
- Provider Architecture
- Visualization Architecture
- Module Boundaries

This document is the authoritative source of truth for frontend application architecture.

---

# 2. Architecture Principles

## Backend First

Frontend architecture must adapt to backend contracts.

Backend contracts remain authoritative.

Frontend architecture must never require backend redesign.

---

## Feature First

Features are the primary organizational unit.

The application should be organized around business capabilities.

Not technical concerns.

---

## Separation Of Concerns

The architecture must clearly separate:

- UI
- Data Fetching
- Mapping
- State Management
- Visualization
- Infrastructure

---

## Replaceable Implementations

The architecture must allow replacement of:

- visualizations
- layouts
- themes
- providers

without requiring domain redesign.

---

# 3. Architectural Flow

The official application flow is:

```text
Backend API
        ↓
Repository
        ↓
DTO
        ↓
Mapper
        ↓
View Model
        ↓
Query Hook
        ↓
UI
```

Visualization flow:

```text
View Model
        ↓
Visualization Model
        ↓
Visualization Component
```

---

# 4. Application Structure

Official structure:

```text
src/

app/

components/
  ui/
  shared/

features/

providers/

hooks/

stores/

services/

lib/

types/

config/

styles/

i18n/

mock/
```

---

## Structure Ownership

### app

Routing.

### components/ui

Design system primitives.

### components/shared

Reusable application components.

### features

Business capabilities.

### providers

Global providers.

### stores

Zustand stores.

### services

Infrastructure services.

### lib

Utilities.

### i18n

Localization.

### mock

Contract-accurate mock providers.

---

# 5. App Router Strategy

The application uses:

```text
Next.js App Router
```

---

## Route Groups

Official route groups:

```text
(public)
(auth)
(admin)
```

---

Example:

```text
src/app

(public)/
  page.tsx

(public)/projects
(public)/blog
(public)/architecture
(public)/ai

(auth)/login

(admin)/admin
```

---

## Public Area

Purpose:

Public visitor experience.

Examples:

```text
/
projects
blog
architecture
ai
```

---

## Authentication Area

Purpose:

Administrative authentication.

Examples:

```text
/login
```

---

## Admin Area

Purpose:

Administrative platform.

Examples:

```text
/admin
/admin/projects
/admin/blog
```

---

# 6. Feature Architecture

Features are organized by capability.

Official structure:

```text
features/
```

---

## Administrative Features

```text
features/admin/

projects/
blog/
architecture/
ai-showcase/
technologies/
experience/
services/
certifications/
media/
settings/
```

---

## Public Features

```text
features/public/

projects/
blog/
architecture/
ai-showcase/
search/
```

---

## Shared Visualization Features

```text
features/visualization/
```

Examples:

```text
graphs
timelines
relationship-maps
capability-maps
architecture-diagrams
```

---

# 7. Internal Feature Structure

Recommended structure:

```text
feature/

components/

queries/

repositories/

mappers/

models/

types/

hooks/

utils/
```

---

Example:

```text
projects/

components/
queries/
repositories/
mappers/
models/
types/
```

---

# 8. Repository Architecture

Repositories own API communication.

Repositories are the only layer that communicates with backend APIs.

---

## Repository Responsibilities

Allowed:

- API calls
- request construction
- response handling

---

Not allowed:

- rendering
- component logic
- UI state

---

## Repository Split Rule

Public and Admin repositories must remain separate.

Allowed:

```text
AdminProjectRepository

PublicProjectRepository
```

---

Forbidden:

```text
ProjectRepository
```

handling both concerns.

---

# 9. Query Architecture

TanStack Query owns server state.

---

## Query Responsibilities

Allowed:

- data retrieval
- caching
- invalidation
- pagination
- background refresh

---

## Query Location

Example:

```text
features/projects/queries/
```

---

Examples:

```text
useProjects()
useProject()
useRelatedProjects()
```

---

## Query Ownership

Server state belongs exclusively to TanStack Query.

---

# 10. Mapping Architecture

DTOs must never be consumed directly by UI components.

---

Required flow:

```text
DTO
↓
Mapper
↓
ViewModel
```

---

## Mapper Location

Example:

```text
features/projects/mappers/
```

---

## Mapper Responsibilities

Allowed:

- normalization
- formatting support
- ViewModel creation

---

Not allowed:

- rendering
- component logic

---

# 11. Model Architecture

The frontend uses:

- Query Models
- View Models
- Visualization Models

As defined in:

```text
docs/frontend-domain-model-v1.0.md
```

---

## Canonical View Model Rule

Each backend domain should map to one canonical View Model.

Example:

```text
Project
↓
ProjectViewModel
```

---

Visualization models derive from View Models.

---

# 12. State Management Architecture

## Zustand

Zustand owns client state.

---

Allowed:

- sidebar state
- theme state
- navigation state
- visualization preferences
- modal state

---

Forbidden:

- API cache
- backend entities
- server state

---

## TanStack Query

TanStack Query owns server state.

---

Allowed:

- API responses
- caching
- invalidation
- pagination

---

Forbidden:

- UI state
- modal state

---

# 13. Provider Architecture

Global providers belong in:

```text
providers/
```

---

Examples:

```text
query-provider
auth-provider
theme-provider
i18n-provider
```

---

## Provider Responsibilities

Providers configure infrastructure.

Providers do not contain feature logic.

---

# 14. Design System Architecture

Design system primitives belong in:

```text
components/ui/
```

---

Examples:

```text
button
input
dialog
sheet
table
```

---

Shared application components belong in:

```text
components/shared/
```

---

Examples:

```text
PageHeader
ContentSurface
SectionContainer
```

---

# 15. Visualization Architecture

Visualization is a first-class capability.

---

Location:

```text
features/visualization/
```

---

Examples:

```text
GraphEngine

TimelineEngine

CapabilityMap

ArchitectureDiagram
```

---

## Visualization Responsibilities

Allowed:

- relationship rendering
- graph rendering
- timeline rendering
- exploration experiences

---

Not allowed:

- business logic
- API ownership

---

# 16. Module Boundary Rules

Features should remain isolated.

---

## Feature Ownership

A feature owns:

- components
- queries
- repositories
- mappers
- models

for its domain.

---

## Shared Functionality

Cross-domain functionality belongs in:

```text
components/shared
lib
services
```

---

# 17. Import Rules

## Public API Rule

Every feature should expose:

```text
index.ts
```

as its public interface.

---

Allowed:

```typescript
import { useProjects } from "@/features/public/projects";
```

---

Avoid:

```typescript
import { useProjects } from "@/features/public/projects/queries/use-projects";
```

---

## No Cross Feature Internals

Features must not import internal files from other features.

Use:

- public APIs
- shared modules

instead.

---

# 18. Mock Architecture

Mocks belong in:

```text
mock/
```

or feature-specific mock providers.

---

## Mock Requirements

Mocks must:

- follow backend contracts
- follow backend schemas
- avoid invented fields

---

## Replacement Rule

The architecture must support:

```text
Mock Provider
↓
Backend Provider
```

without UI redesign.

---

# 19. Future Evolution Rules

The architecture must support:

- additional backend domains
- additional public endpoints
- additional visualizations
- new themes
- multilingual expansion

without major architectural redesign.

---

# 20. Prohibited Practices

The following are prohibited:

- direct fetch calls in components
- DTO rendering
- backend logic in components
- API caching in Zustand
- business rules in UI
- cross-feature internal imports
- mixed admin/public repositories
- hardcoded API URLs
- invented backend contracts
- feature-owned theme logic

---

# 21. Source Of Truth Hierarchy

Architecture governance hierarchy:

1. docs/frontend-master-spec-v1.0.md
2. docs/frontend-project-rules-v1.0.md
3. docs/frontend-architecture-spec-v1.0.md
4. docs/frontend-domain-model-v1.0.md
5. docs/frontend-api-contracts-v1.0.md
6. docs/frontend-bootstrap-plan-v1.0.md
7. docs/external/backend/*
8. implementation prompts

If conflicts exist:

Higher-priority documents win.