# frontend-security-spec-v1.0.md

## Status

Accepted

---

# 1. Purpose

This document defines the frontend security architecture, security principles, authentication strategy, session management rules, route protection requirements, and security implementation standards for the CMD Portfolio Frontend.

It establishes:

- Security Principles
- Authentication Model
- Session Management
- Token Handling
- Route Protection
- API Security
- OWASP Alignment
- CSP Strategy
- Admin Security Rules
- Future Security Evolution

This document is the authoritative source of truth for frontend security implementation.

---

# 2. Security Philosophy

## Backend Owns Security Decisions

The backend is responsible for:

- Authentication validation
- Authorization decisions
- Session validity
- Refresh token validation
- Permission enforcement
- Access control

The frontend must never attempt to replace backend security decisions.

---

## Frontend Owns Security UX

The frontend is responsible for:

- Route protection UX
- Session handling UX
- Login flows
- Logout flows
- Permission-aware rendering
- Authentication state management

---

## Zero Trust Frontend

The frontend must assume:

- clients can be modified
- requests can be forged
- browser state can be manipulated
- routes can be manually accessed

Frontend protections improve UX.

Backend protections enforce security.

---

# 3. Security Principles

## Backend First

Security behavior must follow backend implementation.

The frontend adapts to backend security mechanisms.

Never the reverse.

---

## Principle of Least Privilege

Users should only see functionality appropriate to their permissions.

---

## Defense In Depth

Security should be implemented in multiple layers:

- backend validation
- route protection
- permission-aware rendering
- session validation
- secure transport

---

## Secure By Default

Security should be the default behavior.

Insecure configurations require explicit justification.

---

# 4. Authentication Model

Authentication is based on:

- JWT Access Token
- Refresh Token
- Session Validation
- Token Rotation

The frontend must follow backend authentication contracts.

---

# 5. Token Storage Strategy

## Access Token

Access tokens must be stored:

```text
Memory Only
```

Allowed:

- React state
- Zustand state
- in-memory session providers

---

## Access Token Storage Prohibitions

Access tokens must never be stored in:

- localStorage
- sessionStorage
- IndexedDB
- cookies
- URL parameters

---

## Refresh Token

Refresh tokens must be stored as:

```text
HTTP Only Cookie
```

The frontend must not read refresh tokens directly.

The browser manages refresh token transport.

---

# 6. Session Lifecycle

## Login

Login flow:

```text
Credentials
↓
Backend Validation
↓
Access Token
↓
Refresh Token Cookie
↓
Authenticated Session
```

---

## Session Refresh

When access tokens expire:

```text
Refresh Request
↓
New Access Token
↓
Session Continues
```

---

## Session Expiration

Expired sessions require re-authentication.

The frontend must not attempt to bypass expiration.

---

## Session Revocation

Revoked sessions are immediately invalid.

The frontend must terminate authenticated state when revocation is detected.

---

## Logout

Logout must:

- clear client session state
- invalidate access token state
- notify backend
- remove authenticated UI state

---

# 7. Route Protection Strategy

## Public Routes

Examples:

```text
/
/projects
/blog
/architecture
/ai
```

Accessible without authentication.

---

## Authentication Routes

Examples:

```text
/login
```

Used for administrative authentication.

---

## Admin Routes

Examples:

```text
/admin/*
```

Require authenticated administrative access.

---

## Protected Route Behavior

Unauthenticated access attempts:

```text
Protected Route
↓
Authentication Check
↓
Redirect To Login
```

---

# 8. Middleware Security

Middleware may be used for:

- authentication checks
- route protection
- session validation

Middleware must not:

- replace backend authorization
- perform business authorization decisions

---

# 9. Frontend Authorization Principle

The frontend may:

- hide UI
- disable UI
- conditionally render UI

The frontend may not:

- enforce permissions
- enforce roles
- enforce security decisions

Authorization belongs to the backend.

---

# 10. API Security Rules

## Centralized API Access

API communication must be centralized.

Examples:

```text
repositories
api clients
query layers
```

---

## Authorization Header Management

Authorization headers must be managed centrally.

Feature components must not manually manage tokens.

---

## Unauthorized Responses

401 responses should trigger:

```text
Refresh Attempt
↓
Retry Request
↓
Fail Authentication
↓
Redirect To Login
```

---

## Forbidden Responses

403 responses must be treated as permission failures.

Do not retry.

---

# 11. OWASP Top 10 Alignment

The frontend must align with OWASP Top 10 guidance.

---

## Broken Access Control

Never trust frontend authorization.

Backend remains authoritative.

---

## Cryptographic Failures

Sensitive information must never be stored insecurely.

---

## Injection Risks

Avoid:

- unsafe HTML injection
- dangerous string interpolation
- unsafe URL construction

---

## Security Misconfiguration

Security settings must be explicitly reviewed.

---

## Vulnerable Components

Dependencies must be maintained and reviewed regularly.

---

## Identification & Authentication Failures

Authentication behavior must follow backend contracts.

No custom authentication mechanisms.

---

# 12. XSS Prevention Strategy

## Default Rule

Assume all external content is untrusted.

---

## Dangerous HTML

Avoid:

```tsx
dangerouslySetInnerHTML
```

unless explicitly approved and sanitized.

---

## Content Rendering

User-generated or backend-provided content must be safely rendered.

---

## URL Validation

External URLs must be validated before rendering interactive links.

---

# 13. CSRF Strategy

Authentication relies on:

- access tokens
- refresh token cookies

The frontend must follow backend CSRF protections.

The frontend must not attempt to implement independent CSRF logic.

---

# 14. Content Security Policy Strategy

A Content Security Policy must be supported.

Future deployment configurations should restrict:

- scripts
- frames
- external resources
- unsafe execution

whenever practical.

---

## CSP Compatibility Requirement

Frontend architecture must remain compatible with strict CSP configurations.

Avoid patterns requiring:

```text
unsafe-inline
unsafe-eval
```

unless explicitly justified.

---

# 15. Dependency Security

Dependencies must be:

- actively maintained
- reviewed periodically
- updated regularly

Unused dependencies should be removed.

---

# 16. Environment Variable Rules

Sensitive configuration belongs in environment variables.

Examples:

- API URLs
- analytics configuration
- monitoring configuration

---

## Prohibited Secrets

Frontend must never contain:

- database credentials
- API secrets
- private keys
- refresh token secrets

---

# 17. Admin Security Rules

## No Public Registration

The platform does not support:

```text
/signup
/register
```

---

## No Public Account Creation

Administrative users are created through backend administrative processes.

---

## Login Discovery

The login page may exist at:

```text
/login
```

but should not be promoted in public navigation.

---

## Admin Isolation

Administrative functionality should remain isolated from public experiences.

---

# 18. Security Logging

Frontend may log:

- UI errors
- client-side failures
- monitoring events

Frontend must not log:

- access tokens
- refresh tokens
- credentials
- sensitive session information

---

# 19. Accessibility & Security

Security measures must not:

- break keyboard navigation
- break screen reader support
- violate accessibility requirements

Accessibility remains mandatory.

---

# 20. Future Security Evolution

The architecture should support future adoption of:

- MFA
- Passkeys
- WebAuthn
- Enhanced session controls
- Additional authentication providers

without major redesign.

---

# 21. Security Testing Requirements

Security validation should include:

- authentication testing
- session testing
- route protection testing
- permission-aware rendering testing

---

## Security Review Requirement

Security review is mandatory before production readiness.

Security review occurs during:

```text
Phase 12 — Testing & Production Readiness
```

---

# 22. Prohibited Practices

The following are prohibited:

- localStorage authentication
- sessionStorage authentication
- storing refresh tokens in frontend state
- storing refresh tokens in localStorage
- storing refresh tokens in sessionStorage
- hardcoded credentials
- frontend-only authorization
- bypassing authentication flows
- bypassing route protection
- logging credentials
- logging tokens
- unsafe HTML rendering
- bypassing backend security contracts

Violations must be remediated before a phase can be considered complete.

---

# 23. Security Source Of Truth

Security governance hierarchy:

1. docs/frontend-master-spec-v1.0.md
2. docs/frontend-project-rules-v1.0.md
3. docs/frontend-security-spec-v1.0.md
4. docs/frontend-bootstrap-plan-v1.0.md
5. docs/external/backend/*
6. implementation prompts

If conflicts exist:

Higher-priority documents win.