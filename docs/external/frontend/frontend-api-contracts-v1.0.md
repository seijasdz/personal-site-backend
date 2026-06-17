# Frontend API Contracts v1.0

## Purpose

This document defines how the frontend consumes backend APIs.

It does not redefine backend contracts.

It does not reinterpret backend behavior.

It does not document endpoint payloads.

The backend API catalog remains the single source of truth.

Reference:

```text
docs/external/backend/backend-api-catalog.md
```

Any backend API change must be reflected here before implementation work continues.

---

# Backend Authority Rule

The backend owns:

* Routes
* Request schemas
* Response schemas
* Pagination behavior
* Filtering behavior
* Authentication behavior
* Publication workflow behavior

Frontend code must adapt to backend contracts.

Backend contracts must never be adapted to frontend preferences.

---

# Repository Architecture

Every API interaction must follow:

```text
API
↓
Repository
↓
Mapper
↓
View Model
↓
UI
```

UI components must never consume DTOs directly.

---

# Repository Split Rule

Admin and Public APIs must be separated.

Forbidden:

```text
ProjectRepository
```

handling:

```text
/admin/projects
/public/projects
```

Required:

```text
AdminProjectRepository

PublicProjectRepository
```

Reason:

* Different permissions
* Different caching
* Different invalidation rules
* Different lifecycle

---

# Repository Ownership

## Authentication

```text
AuthRepository
```

Owns:

```text
POST /auth/login
POST /auth/logout
POST /auth/refresh
GET /auth/me
```

---

## Projects

```text
AdminProjectRepository
PublicProjectRepository
```

---

## Blog

```text
AdminBlogPostRepository
AdminBlogCategoryRepository
AdminBlogTagRepository

PublicBlogRepository
```

---

## Architecture

```text
AdminArchitectureRepository
PublicArchitectureRepository
```

---

## AI Showcase

```text
AdminAiShowcaseRepository
PublicAiShowcaseRepository
```

---

## Technologies

```text
AdminTechnologyRepository
```

---

## Experience

```text
AdminExperienceRepository
```

---

## Services

```text
AdminServiceRepository
```

---

## Certifications

```text
AdminCertificationRepository
```

---

## Media

```text
AdminMediaRepository
```

---

## Settings

```text
AdminSettingsRepository
```

---

## Search

```text
PublicSearchRepository
```

---

# Query Key Strategy

Query keys are globally standardized.

## Authentication

```typescript
["auth", "me"]
```

---

## Projects

```typescript
["admin", "projects"]
["admin", "projects", projectId]

["public", "projects"]
["public", "projects", slug]

["public", "related", "projects", slug]
```

---

## Blog

```typescript
["admin", "blog", "posts"]
["admin", "blog", "posts", id]

["admin", "blog", "categories"]
["admin", "blog", "tags"]

["public", "blog"]
["public", "blog", slug]

["public", "related", "blog", slug]
```

---

## Architecture

```typescript
["admin", "architecture"]
["admin", "architecture", id]

["public", "architecture"]
["public", "architecture", slug]

["public", "related", "architecture", slug]
```

---

## AI Showcase

```typescript
["admin", "ai"]
["admin", "ai", id]

["public", "ai"]
["public", "ai", slug]

["public", "related", "ai", slug]
```

---

## Technologies

```typescript
["admin", "technologies"]
["admin", "technologies", id]
```

---

## Experience

```typescript
["admin", "experiences"]
["admin", "experiences", id]
```

---

## Services

```typescript
["admin", "services"]
["admin", "services", id]
```

---

## Certifications

```typescript
["admin", "certifications"]
["admin", "certifications", id]
```

---

## Settings

```typescript
["admin", "home-config"]
["admin", "site-settings"]
```

---

## Search

```typescript
["public", "search", query]
```

---

# DTO Mapping Rules

Every response must be transformed.

Required:

```text
DTO
↓
Mapper
↓
ViewModel
```

Forbidden:

```text
DTO
↓
Component
```

This protects the UI from backend evolution.

---

# Pagination Rules

The frontend must respect backend pagination.

Current backend pagination model:

```text
page
page_size
```

The frontend must not invent:

```text
cursor
offset
infinite token
```

unless backend support exists.

---

# Search Rules

Search must use:

```text
GET /api/v1/public/search
```

The frontend must not implement client-side search engines.

Backend search remains authoritative.

---

# Authentication Rules

Authentication uses:

```text
JWT Access Token
JWT Refresh Token
```

The frontend must support:

```text
Login
Refresh
Logout
Current User
```

Access tokens must never be persisted in unsafe locations.

OWASP guidance must be followed.

---

# Mutation Invalidation Rules

## Project Update

Invalidate:

```text
projects
project detail
related projects
```

---

## Blog Update

Invalidate:

```text
blog list
blog detail
related blog
```

---

## Architecture Update

Invalidate:

```text
architecture list
architecture detail
related architecture
```

---

## AI Update

Invalidate:

```text
ai list
ai detail
related ai
```

---

## Configuration Update

Invalidate:

```text
home config
site settings
```

---

# Public Content Constraints

The following public APIs do not currently exist:

```text
Technologies
Experience
Services
Certifications
Settings
Media
Contact
Messages
Dashboard
```

Frontend public experiences that require these domains must use:

```text
Contract-Accurate Mock Providers
```

until backend APIs are implemented.

No frontend assumptions may be made about future endpoint shapes.

---

# Media Rules

Media upload must use backend multipart endpoints.

Frontend must never assume storage provider details.

The backend owns media storage concerns.

---

# Future Compatibility

The frontend architecture must be prepared for future public APIs:

```text
Hero
Technologies
Experience
Services
Certifications
Settings
Contact
Messages
Dashboard
```

without requiring architectural rewrites.

---

# Forbidden Practices

Forbidden:

```text
Direct fetch inside components

DTO rendering

Ad-hoc query keys

Repository bypassing

Mock payloads that diverge from backend schemas

Backend contract mutation

Frontend-owned API behavior
```

---

# Endpoint Coverage Matrix

| Domain         | Repository                                                 | Public | Admin |
| -------------- | ---------------------------------------------------------- | ------ | ----- |
| Auth           | AuthRepository                                             | Yes    | No    |
| Projects       | AdminProjectRepository / PublicProjectRepository           | Yes    | Yes   |
| Blog           | AdminBlog* / PublicBlogRepository                          | Yes    | Yes   |
| Architecture   | AdminArchitectureRepository / PublicArchitectureRepository | Yes    | Yes   |
| AI Showcase    | AdminAiShowcaseRepository / PublicAiShowcaseRepository     | Yes    | Yes   |
| Technologies   | AdminTechnologyRepository                                  | No     | Yes   |
| Experience     | AdminExperienceRepository                                  | No     | Yes   |
| Services       | AdminServiceRepository                                     | No     | Yes   |
| Certifications | AdminCertificationRepository                               | No     | Yes   |
| Media          | AdminMediaRepository                                       | No     | Yes   |
| Settings       | AdminSettingsRepository                                    | No     | Yes   |
| Search         | PublicSearchRepository                                     | Yes    | No    |

---

# Source of Truth

This document is subordinate to:

```text
docs/external/backend/backend-api-catalog.md
```

When conflicts exist:

```text
Backend API Catalog wins.
```
