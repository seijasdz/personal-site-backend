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
# Backend Domain Model v1.0

**Status:** Accepted

## Purpose

This document defines the business domain model for the CMD Portfolio Backend.

It establishes:

* Aggregate Roots
* Entities
* Value Objects
* Aggregate Boundaries
* Relationships
* Domain Services
* Domain Events
* Domain Invariants

This document is the source of truth for domain design.

Database implementation details belong to:

* database-design-v1.0.md
* backend-erd-v1.0.md

---

# 1. Domain Principles

The domain model follows:

* Domain Driven Design
* Explicit Aggregate Boundaries
* Rich Domain Model
* Infrastructure Independence

The domain layer owns:

* Business Rules
* State Transitions
* Invariants
* Validation Rules

The domain layer must not depend on:

* FastAPI
* SQLAlchemy
* Redis
* Taskiq
* Object Storage
* AI Providers
* External Services

---

# 2. Shared Value Objects

Shared Value Objects belong to the Shared Kernel and may be reused across multiple aggregates.

---

## Slug

Represents a URL-safe unique identifier.

Examples:

```text
my-awesome-project
rag-powered-assistant
portfolio-redesign
```

Responsibilities:

* normalization
* validation
* uniqueness support

---

## SeoMeta

Represents SEO metadata.

Attributes:

```text
title
description
keywords
og_image
```

Responsibilities:

* SEO metadata
* OpenGraph metadata

---

## PublicationStatus

Represents publication state.

Allowed values:

```text
draft
published
archived
```

---

## ProjectType

Represents project classification.

Allowed values:

```text
personal
professional
open_source
experimental
research
```

---

## TechnologyCategory

Represents technology classification.

Allowed values:

```text
language
framework
database
cloud
ai
devops
tool
```

---

## ProjectLink

Represents a project-related external resource.

Attributes:

```text
label
url
type
```

Examples:

```text
GitHub
Live Demo
Documentation
Architecture Diagram
Video Demo
Case Study
```

---

## ProjectMetric

Represents a measurable project outcome.

Attributes:

```text
label
value
```

Examples:

```text
Latency Reduction → 40%

Availability → 99.9%

Requests Per Day → 250000
```

---

## CallToAction

Represents a configurable action link.

Attributes:

```text
label
url
target
```

Examples:

```text
View Projects
Contact Me
Download Resume
Schedule Call
```

---

# 3. Identity Domain

## User (Aggregate Root)

Represents an administrative user.

Responsibilities:

* authentication identity
* authorization identity

Attributes:

```text
id
email
display_name
password_hash
role
is_active
created_at
updated_at
```

Relationships:

```text
User
 └── Session[]
```

---

## Session (Aggregate Root)

Represents an authenticated session.

Responsibilities:

* refresh token lifecycle
* session revocation
* device tracking

Attributes:

```text
id
user_id
refresh_token_hash
expires_at
revoked_at
last_seen_at
```

---

## Invariants

Revoked sessions:

```text
must never be reusable
```

---

# 4. Media Domain

## MediaAsset (Aggregate Root)

Represents a managed media resource.

Responsibilities:

* media metadata
* storage reference
* media lifecycle

Attributes:

```text
id

storage_path

filename
mime_type

size

width
height

checksum

metadata

alt_text

created_at
updated_at
```

Derived:

```text
url
thumbnail_url
```

Referenced by:

* Project
* BlogPost
* ArchitectureEntry
* AiShowcaseEntry
* ExperienceEntry
* Certification
* SiteSettings

---

## Domain Events

```text
MediaUploadedEvent
```

---

# 5. Technology Domain

## Technology (Aggregate Root)

Represents a reusable technology catalog entry.

Examples:

```text
Python
FastAPI
PostgreSQL
AWS
Docker
LangChain
```

Attributes:

```text
id

name
slug

description

website

category

icon_media_id
```

Where:

```text
category ∈ TechnologyCategory
```

Technology is globally reusable.

Referenced by:

* Project
* BlogPost
* ArchitectureEntry
* AiShowcaseEntry
* ExperienceEntry
* Certification

---

# 6. Projects Domain

## Project (Aggregate Root)

Represents a portfolio project.

Responsibilities:

* project presentation
* project publication
* project discoverability

Attributes:

```text
id

title
slug

summary
description

project_type

publication_status

is_featured

publish_at

seo_meta

cover_media_id

links[]

metrics[]

created_at
updated_at
```

Relationships:

```text
Project
 ├── Technology[]
 ├── MediaAsset
 └── Related Projects[]
```

Manual related content override is supported.

---

## Invariants

Published projects:

```text
must have title
must have slug
must have summary
```

Featured projects:

```text
must already be published
```

---

## Domain Events

```text
ProjectPublishedEvent
ProjectArchivedEvent
ProjectFeaturedEvent
```

---

# 7. Blog Domain

## BlogCategory (Aggregate Root)

Represents a reusable blog category.

Attributes:

```text
id
name
slug
description
```

---

## BlogTag (Aggregate Root)

Represents a reusable blog tag.

Attributes:

```text
id
name
slug
```

---

## BlogPost (Aggregate Root)

Represents a published article.

Attributes:

```text
id

title
slug

excerpt
content

reading_time

publication_status

is_featured

publish_at

seo_meta

cover_media_id

created_at
updated_at
```

Relationships:

```text
BlogPost
 ├── BlogCategory
 ├── BlogTag[]
 ├── Technology[]
 ├── MediaAsset
 └── Related BlogPosts[]
```

Manual related content override is supported.

---

## Invariants

Published posts:

```text
must have title
must have slug
must have content
```

Featured posts:

```text
must already be published
```

---

## Domain Events

```text
BlogPostPublishedEvent
BlogPostArchivedEvent
```

---

# 8. Architecture Domain

## ArchitectureEntry (Aggregate Root)

Represents architecture-focused content.

Attributes:

```text
id

title
slug

summary
content

publication_status

is_featured

publish_at

seo_meta

cover_media_id

created_at
updated_at
```

Relationships:

```text
ArchitectureEntry
 ├── Technology[]
 ├── MediaAsset
 └── Related Architecture Entries[]
```

---

## Domain Events

```text
ArchitectureEntryPublishedEvent
ArchitectureEntryArchivedEvent
```

---

# 9. AI Domain

## AiShowcaseEntry (Aggregate Root)

Represents AI engineering showcases.

Attributes:

```text
id

title
slug

summary
content

publication_status

is_featured

publish_at

seo_meta

cover_media_id

created_at
updated_at
```

Relationships:

```text
AiShowcaseEntry
 ├── Technology[]
 ├── MediaAsset
 └── Related AI Entries[]
```

---

## Domain Events

```text
AiShowcaseEntryPublishedEvent
AiShowcaseEntryArchivedEvent
```

---

# 10. Career Domain

## ExperienceEntry (Aggregate Root)

Represents professional experience.

Attributes:

```text
id

company
company_url

position

description

start_date
end_date

is_current

display_order

logo_media_id

created_at
updated_at
```

Relationships:

```text
ExperienceEntry
 ├── Technology[]
 └── MediaAsset
```

---

## Invariants

Current positions:

```text
is_current=true

end_date must be null
```

---

## Certification (Aggregate Root)

Represents a certification.

Attributes:

```text
id

title
slug

issuer

issued_at
expires_at

credential_id
credential_url

is_featured

badge_media_id

created_at
updated_at
```

Relationships:

```text
Certification
 ├── Technology[]
 └── MediaAsset
```

---

# 11. Services Domain

## Service (Aggregate Root)

Represents a professional service offering.

Attributes:

```text
id

title
slug

summary
description

icon_key

display_order

is_active

created_at
updated_at
```

Examples:

```text
backend
cloud
ai
architecture
consulting
```

Responsibilities:

* service presentation
* service ordering
* service activation

---

# 12. Communication Domain

## ContactRequest (Aggregate Root)

Represents an inbound contact request.

Attributes:

```text
id

name
email

subject

company

message

status

created_at
updated_at
```

Status values:

```text
received
in_progress
resolved
spam
```

---

## Invariants

Resolved requests:

```text
must not return to received state
```

---

## Domain Events

```text
ContactRequestReceivedEvent
ContactRequestResolvedEvent
```

---

# 13. Configuration Domain

## SiteSettings (Aggregate Root)

Represents global site configuration.

Attributes:

```text
site_name
site_description

site_url

logo_media_id

default_seo
```

Responsibilities:

* branding
* SEO defaults
* site identity

---

## HomeConfig (Aggregate Root)

Represents homepage configuration.

Attributes:

```text
hero_title
hero_subtitle

hero_primary_cta
hero_secondary_cta

featured_projects_limit
featured_posts_limit
```

Where:

```text
hero_primary_cta: CallToAction
hero_secondary_cta: CallToAction
```

Responsibilities:

* homepage configuration
* homepage content settings

---

# 14. Domain Services

Domain Services represent concepts that do not naturally belong to a single aggregate.

---

## SlugService

Responsibilities:

* slug generation
* slug normalization

---

## ReadingTimeCalculator

Responsibilities:

* reading time calculation

---

## RelatedContentResolver

Responsibilities:

* similarity calculation
* content discovery
* related content generation

---

## PublicationScheduler

Responsibilities:

* publish_at evaluation
* publication readiness
* scheduled publishing

---

# 15. Domain Events

Supported domain events:

```text
ProjectPublishedEvent
ProjectArchivedEvent
ProjectFeaturedEvent

BlogPostPublishedEvent
BlogPostArchivedEvent

ArchitectureEntryPublishedEvent
ArchitectureEntryArchivedEvent

AiShowcaseEntryPublishedEvent
AiShowcaseEntryArchivedEvent

MediaUploadedEvent

ContactRequestReceivedEvent
ContactRequestResolvedEvent
```

Domain events are internal.

Domain events are not integration events.

---

# 16. Aggregate Relationships Summary

```text
User
 └── Session

Project
 ├── Technology
 ├── MediaAsset
 └── Project

BlogPost
 ├── BlogCategory
 ├── BlogTag
 ├── Technology
 ├── MediaAsset
 └── BlogPost

ArchitectureEntry
 ├── Technology
 └── MediaAsset

AiShowcaseEntry
 ├── Technology
 └── MediaAsset

ExperienceEntry
 ├── Technology
 └── MediaAsset

Certification
 ├── Technology
 └── MediaAsset

SiteSettings
 └── MediaAsset
```

---

# 17. Domain Invariants Summary

## Publication

Published content:

```text
must have title
must have slug
```

Featured content:

```text
must already be published
```

---

## Scheduling

Scheduled publication:

```text
publish_at must be in the future
```

---

## Experience

Current experience:

```text
is_current=true

end_date=null
```

---

## Sessions

Revoked sessions:

```text
must not be reusable
```

---

## Contact Requests

Resolved requests:

```text
must not return to received state
```
