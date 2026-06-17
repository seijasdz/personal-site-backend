# frontend-project-rules-v1.0.md

## Status

Accepted

---

# 1. Purpose

This document defines the mandatory implementation rules for the CMD Portfolio Frontend.

It establishes:

- Development Rules
- Architecture Rules
- Folder Structure Rules
- Component Rules
- State Management Rules
- API Integration Rules
- Accessibility Rules
- Internationalization Rules
- Testing Rules
- Reporting Rules
- Audit Rules

This document is the authoritative source of truth for frontend implementation practices.

All implementation prompts, generated tasks, and development activities must comply with these rules.

---

# 2. Backend Authority Rules

## Backend Is The Source Of Truth

The backend is authoritative.

The frontend must adapt to:

- backend domain models
- backend API contracts
- backend workflows
- backend publication rules
- backend authorization rules
- backend discovery rules
- backend search behavior

The frontend must never require backend redesign.

---

## No Frontend-Invented Domain Concepts

The frontend may define:

- View Models
- Presentation Models
- Query Models
- Visualization Models

The frontend must not define:

- Domain Entities
- Business Rules
- Workflow Rules
- Publication Rules
- Authorization Rules

---

## Endpoint Traceability Requirement

Every implemented frontend feature must be traceable to one or more existing backend endpoints.

If an endpoint does not exist:

- the feature is not considered implementable
- the requirement must be documented
- the dependency must be explicitly identified

---

## Backend Contract Verification

Before implementing any feature:

Verify:

- endpoint exists
- endpoint behavior is documented
- response contract is understood
- request contract is understood

Implementation must never rely on assumptions.

---

# 3. General Development Rules

## TypeScript Strict Mode

Strict mode is mandatory.

No disabling strict checks.

---

## No Any

Avoid `any`.

Use:

- explicit types
- inferred types
- unknown when appropriate

---

## English First

All source code must be written in English.

Includes:

- variables
- functions
- components
- comments
- documentation

---

## No Hardcoded User Strings

User-facing text must never be hardcoded.

Use translation keys.

Bad:

```tsx
<h1>Projects</h1>
```

Good:

```tsx
<h1>{t("projects.title")}</h1>
```

---

## No Hardcoded Design Values

Do not hardcode:

- colors
- spacing
- typography values
- motion values

Use tokens.

---

## Prefer Composition

Prefer composition over inheritance and large monolithic components.

---

# 4. Project Structure Rules

Official structure:

```text
src/

app/

components/
  ui/
  shared/

features/

hooks/

lib/

providers/

services/

stores/

types/

i18n/

styles/

mock/

config/
```

---

## Feature Ownership

Business-facing functionality belongs in:

```text
features/
```

Examples:

```text
projects
blog
architecture
ai-showcase
authentication
experience
services
settings
```

---

## Shared Components

Reusable UI belongs in:

```text
components/
```

Feature-specific UI belongs inside the feature.

---

# 5. Component Architecture Rules

## Component Categories

### UI Components

Pure presentation.

Examples:

```text
Button
Dialog
Card
Input
```

---

### Shared Components

Reusable application-level components.

Examples:

```text
PageHeader
ContentSurface
Timeline
GraphCanvas
```

---

### Feature Components

Domain-specific UI.

Examples:

```text
ProjectTimeline
ArchitectureDiagram
AiShowcasePipeline
```

---

## Single Responsibility

Components should have one responsibility.

Avoid large components.

---

## UI Abstraction Rule

Visual implementations must be replaceable.

Bad:

```tsx
<ProjectTimelinePage />
```

Good:

```tsx
<ProjectExperience />
```

The visual representation can evolve independently.

---

# 6. Design System Rules

## Token Driven Design

All design values originate from tokens.

Examples:

```css
--surface
--text-primary
--accent
--border
--motion-fast
```

---

## Domain Identity System

Each domain may define:

- visual style
- visualization style
- motion style

But must remain within the shared design system.

---

## Theme Independence

Features must not depend on specific colors.

Themes own visual identity.

---

# 7. Accessibility Rules

Accessibility is mandatory.

Not optional.

---

## Semantic HTML

Prefer:

```html
main
section
article
header
nav
aside
footer
```

Avoid generic div nesting.

---

## Keyboard Navigation

All interactive elements must support keyboard access.

---

## Focus Visibility

Visible focus states are required.

---

## Screen Readers

Proper:

- labels
- landmarks
- ARIA usage

must be implemented.

---

## Reduced Motion

Respect:

```css
prefers-reduced-motion
```

---

# 8. Internationalization Rules

## Translation Driven

User-facing strings must use translation keys.

---

## Locale Ready

Architecture must support:

```text
en
es
future locales
```

without refactoring.

---

## Formatting

Use locale-aware formatting for:

- dates
- numbers
- currencies

---

# 9. State Management Rules

## Zustand Usage

Allowed:

- UI state
- modal state
- navigation state
- visualization state
- user preferences

---

Not allowed:

- server state
- API cache
- backend entities

---

## TanStack Query Usage

Mandatory for:

- API data
- caching
- mutations
- invalidation
- pagination

---

TanStack Query owns server state.

---

# 10. API Integration Rules

## Repository Pattern

Frontend API access must be centralized.

Example:

```text
ProjectRepository
BlogRepository
```

---

## DTO Mapping

Backend DTOs must remain isolated.

Map backend responses into frontend models.

---

## Error Handling

Use centralized error handling.

Avoid duplicated logic.

---

## No Direct Fetch Calls In Components

Bad:

```tsx
useEffect(() => {
 fetch(...)
})
```

Good:

```tsx
useQuery(...)
```

through repositories and query hooks.

---

# 11. Mock Data Rules

## Contract Accurate Mocks

Mocks must mirror backend contracts.

---

## No Invented Fields

Do not invent:

- backend properties
- backend workflows
- backend capabilities

---

## Temporary Only

Mocks exist for:

- design validation
- UX validation
- visualization validation

They are not production data.

---

## Provider Replacement Rule

The architecture must support:

```text
Mock Provider
```

→

```text
Backend Provider
```

without UI redesign.

---

# 12. Visualization Rules

Visualization is a first-class feature.

---

Preferred patterns:

- Graphs
- Timelines
- Relationship Maps
- Architecture Diagrams
- Capability Maps
- Editorial Experiences

---

Avoid:

- repetitive card grids
- generic portfolio layouts

---

## Data Driven Visualizations

Visualizations must derive from real backend content structures.

---

# 13. Motion Rules

Motion communicates:

- relationships
- transitions
- focus
- hierarchy

---

Motion should never exist solely for decoration.

---

## Motion Tokens

Animations must use centralized motion definitions.

No arbitrary animation values.

---

# 14. Testing Rules

## Unit Tests

Required for:

- utilities
- hooks
- business adapters

---

## Integration Tests

Required for:

- repositories
- query flows
- feature interactions

---

## E2E Tests

Required for:

- critical public flows
- authentication flows
- admin flows

---

## Accessibility Testing

Accessibility testing is required.

---

# 15. Reporting Rules

Every implementation prompt must generate a report.

Location:

```text
docs/reports/
```

---

Reports must contain:

- completed work
- files modified
- architectural decisions
- blockers
- known limitations
- follow-up actions

---

# 16. Audit Rules

## No Continuous Micro-Audits

Avoid excessive review cycles.

---

## Phase Audit Model

Audits occur:

- at phase completion

not after every slice.

---

## Audit Scope

Validate:

- architecture
- code quality
- accessibility
- backend alignment
- design system compliance

---

# 17. Phase Alignment Rules

Before implementation begins:

Validate:

- Phase Number
- Phase Name
- Goals
- Scope
- Deliverables
- Dependencies

against:

```text
frontend-bootstrap-plan-v1.0.md
```

---

## Stop-On-Mismatch Rule

Any mismatch must stop implementation.

---

## Bootstrap Plan Authority

The bootstrap plan is authoritative.

Implementation must not override it.

---

# 18. Future Evolution Rules

Frontend architecture must support:

- visual redesigns
- new themes
- new visualizations
- new languages
- future backend expansion

without major rewrites.

---

## Future Backend Expansion Rule

Frontend must not assume current backend capabilities are final.

Frontend should remain extensible.

Example:

Future backend fields may appear.

The architecture should allow adoption without redesign.

---

# 19. Prohibited Practices

The following are prohibited:

- hardcoded colors
- hardcoded motion values
- hardcoded user-facing strings
- direct fetch calls in UI components
- business logic in components
- backend rule duplication
- invented backend fields
- invented endpoints
- invented workflows
- excessive component size
- accessibility bypasses
- disabling strict typing
- bypassing bootstrap phase validation
- bypassing report generation
- bypassing backend contract verification

Violations require remediation before a phase can be considered complete.