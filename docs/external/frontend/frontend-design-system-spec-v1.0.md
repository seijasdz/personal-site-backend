# frontend-design-system-spec-v1.0.md

## Status

Accepted

---

# 1. Purpose

This document defines the visual design system, interaction language, motion philosophy, information presentation principles, and theming architecture for the CMD Portfolio Frontend.

It establishes:

- Design Principles
- Theme Architecture
- Token Architecture
- Typography Rules
- Layout Rules
- Motion Rules
- Visualization Rules
- Domain Identity Rules
- Accessibility Requirements
- Responsive Strategy

This document is the authoritative source of truth for frontend visual design.

---

# 2. Design Philosophy

The platform is not a portfolio template.

The platform is an engineering platform.

The visual experience should communicate:

- Technical Depth
- Systems Thinking
- Engineering Discipline
- Architectural Thinking
- Curiosity
- Creativity

The experience should feel:

- modern
- intentional
- information-rich
- technically credible

without feeling corporate or sterile.

---

# 3. Experience Philosophy

The site should feel like an exploration.

Not a collection of pages.

The user should progressively discover:

- Projects
- Architecture
- AI Work
- Technologies
- Experience
- Writing

through movement and exploration.

---

## Scroll First Navigation

The homepage should primarily function as a guided scroll experience.

Navigation assists discovery.

Navigation does not replace discovery.

---

## Section-Based Storytelling

The homepage should be composed of distinct content experiences.

Each section should feel intentionally designed for its content.

Avoid repeating identical layouts.

---

# 4. Visual Identity

## Design Inspiration

The platform may take inspiration from:

- Vercel
- Anthropic
- Linear
- Stripe
- Datadog
- Grafana

The platform must not imitate any product directly.

---

## Desired Characteristics

The visual language should be:

- minimal
- sophisticated
- information-dense
- motion-aware
- engineering-focused

---

# 5. Theme Architecture

## Theme Ownership

Themes own visual identity.

Features do not own visual identity.

---

## Theme Independence Rule

Feature implementations must not depend on:

- specific colors
- specific typography values
- specific spacing values

Themes control presentation.

---

## Future Theme Support

The architecture must support:

- dark themes
- light themes
- future custom themes

without feature rewrites.

---

# 6. Color System

## Primary Palette

Initial palette direction:

```text
Near Black
Graphite
Off White
Muted Gray
Subtle Blue Accent
Subtle Violet Accent
```

Inspired by modern engineering products.

---

## Color Usage Philosophy

Color should communicate:

- hierarchy
- state
- relationships

Color should not be decorative noise.

---

## Domain Accent System

Domains may receive distinct accents.

Examples:

```text
Projects → Blue

Architecture → Cyan

AI Showcase → Violet

Experience → Emerald

Blog → Amber
```

These are implementation details.

The token system owns them.

---

# 7. Token Architecture

All design values must originate from tokens.

---

## Color Tokens

Examples:

```css
--surface
--surface-secondary

--text-primary
--text-secondary

--border

--accent

--success
--warning
--danger
```

---

## Typography Tokens

Examples:

```css
--font-heading
--font-body

--text-xs
--text-sm
--text-md
--text-lg
--text-xl
```

---

## Spacing Tokens

Examples:

```css
--space-xs
--space-sm
--space-md
--space-lg
--space-xl
```

---

## Radius Tokens

Examples:

```css
--radius-sm
--radius-md
--radius-lg
```

---

## Motion Tokens

Examples:

```css
--motion-fast
--motion-normal
--motion-slow
```

---

# 8. Typography System

Typography should prioritize readability.

---

## Typography Goals

Support:

- long-form reading
- technical documentation
- visual hierarchy
- accessibility

---

## Heading Philosophy

Headings should be:

- concise
- confident
- readable

Avoid excessive decorative typography.

---

## Content Typography

Long-form content should support:

- articles
- architecture writeups
- project case studies
- AI documentation

---

# 9. Layout System

## Layout Philosophy

Layouts should adapt to content.

Content should not be forced into identical containers.

---

## Avoid Template Thinking

Avoid:

```text
Card Grid
Card Grid
Card Grid
Card Grid
```

for every domain.

---

## Domain-Specific Experiences

Different domains may use:

- timelines
- editorial layouts
- diagrams
- graphs
- relationship maps

---

# 10. Section Identity System

Each domain should feel distinct.

Examples:

```text
Projects
```

may emphasize:

- outcomes
- timelines
- relationships

---

```text
Architecture
```

may emphasize:

- diagrams
- systems
- decisions

---

```text
AI Showcase
```

may emphasize:

- pipelines
- workflows
- experiments

---

```text
Blog
```

may emphasize:

- reading
- discovery
- editorial presentation

---

# 11. Motion Philosophy

Motion is functional.

Motion is not decoration.

---

## Motion Goals

Motion should communicate:

- relationships
- transitions
- focus
- hierarchy

---

## Motion Requirements

Motion must support:

- accessibility
- performance
- reduced motion

---

## Motion Consistency

All animations must use:

- motion tokens
- motion utilities

Avoid arbitrary animation values.

---

# 12. Visualization Philosophy

Visualizations are first-class features.

Not decorative enhancements.

---

## Visualization Goals

Help users understand:

- relationships
- capabilities
- technologies
- systems
- experience

---

## Preferred Visualizations

Examples:

- relationship graphs
- technology ecosystems
- capability maps
- timelines
- architecture diagrams
- knowledge maps

---

## Avoid

Avoid:

- repetitive card grids
- generic portfolio layouts
- visual duplication

---

# 13. Hero Philosophy

The hero should feel distinctive.

The hero is one of the few intentionally expressive areas.

---

## Current State

The hero may initially use contract-accurate mock content.

---

## Future State

The hero must eventually become backend-driven.

The architecture must support replacement without redesign.

---

# 14. Component Styling Rules

Components should be visually neutral.

The design system owns visual identity.

---

## Styling Ownership

Allowed:

```text
tokens
themes
design system utilities
```

---

Avoid:

```text
feature-specific hardcoded styling
```

---

# 15. Accessibility Requirements

Accessibility is mandatory.

---

## Color Contrast

All content must meet accessibility requirements.

---

## Keyboard Navigation

All interactive experiences must support keyboard navigation.

---

## Screen Readers

Semantic structure must be preserved.

---

## Reduced Motion

The platform must respect:

```css
prefers-reduced-motion
```

---

# 16. Responsive Strategy

Responsive behavior is mandatory.

---

## Mobile First

Design should function correctly on:

- mobile
- tablet
- desktop

---

## Progressive Enhancement

Larger screens may expose:

- richer layouts
- larger visualizations
- additional context

without breaking smaller screens.

---

# 17. Semantic Structure Requirements

Visual styling must not replace semantics.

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

over generic containers.

---

## Screen Reader Support

Semantic structure must remain meaningful regardless of visual design changes.

---

# 18. Future Evolution Rules

The design system must support:

- complete visual redesigns
- new themes
- new visualizations
- new motion systems

without requiring feature rewrites.

---

## Design Independence Principle

Content structure and visual presentation must remain independent.

Example:

```text
Project
```

may be visualized as:

```text
Timeline
Graph
Editorial Story
Relationship Map
```

without changing underlying content models.

---

# 19. Prohibited Practices

The following are prohibited:

- hardcoded colors
- hardcoded spacing values
- hardcoded typography values
- hardcoded motion values
- repetitive portfolio-template layouts
- visual duplication across domains
- accessibility bypasses
- component-owned visual identity
- theme-dependent feature logic

---

# 20. Source Of Truth Hierarchy

Visual design governance hierarchy:

1. docs/frontend-master-spec-v1.0.md
2. docs/frontend-project-rules-v1.0.md
3. docs/frontend-design-system-spec-v1.0.md
4. docs/frontend-bootstrap-plan-v1.0.md
5. implementation prompts

If conflicts exist:

Higher-priority documents win.