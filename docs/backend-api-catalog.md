# Backend API Catalog

**Date:** 2026-06-16
**Source:** `src/main.py`, all registered routers, `app.openapi()`
**Type:** Factual inventory — no recommendations or gap analysis

---

## Executive Summary

The backend exposes **82 HTTP endpoints** across **13 domains**, registered in FastAPI via `src/main.py`.

- **15** public endpoints (no authentication)
- **64** admin endpoints (Bearer JWT + role check)
- **2** authenticated-user endpoints (Bearer JWT, auth domain)
- **1** internal endpoint (`/health`)

All API routes use the `/api/v1` prefix except `/health`. Admin routes use the `/api/v1/admin/*` prefix. Public content routes use `/api/v1/public/*`. Authentication routes use `/api/v1/auth/*`.

Authentication uses a **dual transport model**:

- **Access token:** returned in JSON on login/refresh; sent by clients via `Authorization: Bearer <access_token>` on protected routes (`HTTPBearer` scheme in OpenAPI).
- **Refresh token:** issued and rotated via an **HttpOnly cookie** named `refresh_token` (configurable via `AUTH_REFRESH_TOKEN_COOKIE_NAME`). Never returned in JSON request or response bodies.

Admin content, media, and configuration operations require roles: `superadmin`, `admin`, or `editor`.

**Not implemented as HTTP endpoints:** Dashboard, Messages, Observability APIs, public Technologies/Services/Experience/Certifications/Settings/Media/Contact endpoints.

---

## Domain Summary Table

| Domain | Public Endpoints | Admin Endpoints | Total |
| ------ | ---------------- | --------------- | ----- |
| Authentication | 2 | 0 | 4 |
| Dashboard | 0 | 0 | 0 |
| Projects | 3 | 7 | 10 |
| Blog | 3 | 17 | 20 |
| Architecture | 3 | 7 | 10 |
| AI Showcase | 3 | 7 | 10 |
| Technologies | 0 | 5 | 5 |
| Experience | 0 | 5 | 5 |
| Services | 0 | 5 | 5 |
| Certifications | 0 | 5 | 5 |
| Media | 0 | 2 | 2 |
| Messages | 0 | 0 | 0 |
| Settings | 0 | 4 | 4 |
| Search | 1 | 0 | 1 |
| Health | 0 | 0 | 1 |
| Discovery | 4 | 0 | 4 |
| **Total** | **15** | **64** | **82** |

Note: Authentication total includes 2 public endpoints (`login`, `refresh`) and 2 authenticated-user endpoints (`logout`, `/me`) that require Bearer JWT but are not admin routes. The `refresh` endpoint authenticates via the refresh-token cookie, not the Bearer header. Discovery endpoints are also documented under Projects, Blog, Architecture, and AI Showcase; the Discovery row counts the four `/{slug}/related` endpoints separately for visibility.

---
## Authentication

**Endpoint count:** 4

**Capability summary:** Login, refresh, logout, current user profile

**Token transport**

| Token | Issued on | Client storage | Sent via |
| ----- | --------- | -------------- | -------- |
| Access token | `POST /auth/login`, `POST /auth/refresh` | Memory (client responsibility) | `Authorization: Bearer` header |
| Refresh token | `POST /auth/login`, `POST /auth/refresh` (rotated) | HttpOnly cookie (browser) | `Cookie: refresh_token=...` on refresh |

Cookie attributes (defaults): `HttpOnly`; `SameSite=Lax`; `Path=/`; `Secure` auto-enabled for staging/production, disabled for local/dev/test. Clients must use credentialed requests (`credentials: include` / `withCredentials: true`) on login, refresh, and logout.

#### 1. POST `/api/v1/auth/login`

| Field | Value |
| ----- | ----- |
| **Domain** | Authentication |
| **Visibility** | Public |
| **Summary** | Login |
| **Authentication Required** | No |
| **Permissions / Roles** | None |
| **Pagination** | None |
| **Request Body** | LoginRequest |
| **Response Body** | LoginResponse |
| **Response Headers** | `Set-Cookie: refresh_token=...` (HttpOnly) |

**Path Parameters**

None

**Query Parameters**

None

**Request schema (`LoginRequest`)**

| Field | Type | Required |
| ----- | ---- | -------- |
| `email` | string (email) | yes |
| `password` | string | yes |

**Response schema (`LoginResponse`)**

| Field | Type | Required |
| ----- | ---- | -------- |
| `access_token` | string | yes |
| `token_type` | string | yes (default: `"bearer"`) |
| `access_token_expires_at` | datetime (ISO 8601) | yes |
| `session_id` | UUID | yes |

**Notes**

- Refresh token is **not** included in the JSON response.
- Refresh token is written to the HttpOnly `refresh_token` cookie on success.
- Cookie `Max-Age` follows `JWT_REFRESH_TOKEN_TTL_SECONDS` (default 604800).

#### 2. POST `/api/v1/auth/logout`

| Field | Value |
| ----- | ----- |
| **Domain** | Authentication |
| **Visibility** | Authenticated User |
| **Summary** | Logout |
| **Authentication Required** | Yes |
| **Permissions / Roles** | Any authenticated user with valid Bearer access token |
| **Pagination** | None |
| **Request Body** | LogoutRequest |
| **Response Body** | 204 No Content |
| **Response Headers** | `Set-Cookie: refresh_token=; Max-Age=0` (cookie cleared) |

**Path Parameters**

None

**Query Parameters**

None

**Request schema (`LogoutRequest`)**

| Field | Type | Required |
| ----- | ---- | -------- |
| `session_id` | UUID | yes |

**Notes**

- Requires `Authorization: Bearer <access_token>` header.
- Clears the refresh-token cookie on every response (including idempotent cases).
- Revokes the server session identified by `session_id` when it belongs to the authenticated user.

#### 3. GET `/api/v1/auth/me`

| Field | Value |
| ----- | ----- |
| **Domain** | Authentication |
| **Visibility** | Authenticated User |
| **Summary** | Get Current User Profile |
| **Authentication Required** | Yes |
| **Permissions / Roles** | Any authenticated user with valid Bearer access token |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | CurrentUserResponse |

**Path Parameters**

None

**Query Parameters**

None

**Notes**

None

#### 4. POST `/api/v1/auth/refresh`

| Field | Value |
| ----- | ----- |
| **Domain** | Authentication |
| **Visibility** | Public |
| **Summary** | Refresh Session |
| **Authentication Required** | No |
| **Permissions / Roles** | None |
| **Pagination** | None |
| **Request Body** | None |
| **Request Cookie** | `refresh_token` (HttpOnly; required) |
| **Response Body** | RefreshResponse |
| **Response Headers** | `Set-Cookie: refresh_token=...` (HttpOnly; rotated token) |

**Path Parameters**

None

**Query Parameters**

None

**Response schema (`RefreshResponse`)**

| Field | Type | Required |
| ----- | ---- | -------- |
| `access_token` | string | yes |
| `token_type` | string | yes (default: `"bearer"`) |
| `access_token_expires_at` | datetime (ISO 8601) | yes |

**Notes**

- No request body. The `RefreshRequest` schema was removed from the contract.
- Refresh token is read from the `refresh_token` cookie; missing cookie returns `401` with `"Missing refresh token cookie."`.
- On success, the refresh token is **rotated** server-side and the new value is set via `Set-Cookie`.
- Refresh token is **not** included in the JSON response.
- Clients must send credentialed requests so the browser attaches the cookie.

---
## Dashboard

**Endpoint count:** 0

**Capability summary:** Not implemented. No dashboard router registered in `src/main.py`.

No endpoints.

---
## Projects

**Endpoint count:** 10

**Capability summary:** Admin CRUD, publish/archive, public list/detail, related content, filtering by featured and project_type

#### 1. POST `/api/v1/admin/projects`

| Field | Value |
| ----- | ----- |
| **Domain** | Projects |
| **Visibility** | Admin |
| **Summary** | Create Project |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | CreateProjectRequest |
| **Response Body** | ProjectResponse |

**Path Parameters**

None

**Query Parameters**

None

**Notes**

Includes all publication statuses; soft delete on DELETE

#### 2. GET `/api/v1/admin/projects`

| Field | Value |
| ----- | ----- |
| **Domain** | Projects |
| **Visibility** | Admin |
| **Summary** | List Projects |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | Offset Pagination |
| **Request Body** | None |
| **Response Body** | ProjectListResponse |

**Path Parameters**

None

**Query Parameters**

- `page` — integer, optional, default `1`
- `page_size` — integer, optional, default `20`

**Notes**

Includes all publication statuses; soft delete on DELETE

#### 3. GET `/api/v1/admin/projects/{project_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Projects |
| **Visibility** | Admin |
| **Summary** | Get Project |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | ProjectResponse |

**Path Parameters**

- `project_id` — string

**Query Parameters**

None

**Notes**

Includes all publication statuses; soft delete on DELETE

#### 4. PATCH `/api/v1/admin/projects/{project_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Projects |
| **Visibility** | Admin |
| **Summary** | Update Project |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | UpdateProjectRequest |
| **Response Body** | ProjectResponse |

**Path Parameters**

- `project_id` — string

**Query Parameters**

None

**Notes**

Includes all publication statuses; soft delete on DELETE

#### 5. DELETE `/api/v1/admin/projects/{project_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Projects |
| **Visibility** | Admin |
| **Summary** | Delete Project |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | 204 No Content |

**Path Parameters**

- `project_id` — string

**Query Parameters**

None

**Notes**

Includes all publication statuses; soft delete on DELETE

#### 6. POST `/api/v1/admin/projects/{project_id}/archive`

| Field | Value |
| ----- | ----- |
| **Domain** | Projects |
| **Visibility** | Admin |
| **Summary** | Archive Project |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | ProjectResponse |

**Path Parameters**

- `project_id` — string

**Query Parameters**

None

**Notes**

Includes all publication statuses; soft delete on DELETE

#### 7. POST `/api/v1/admin/projects/{project_id}/publish`

| Field | Value |
| ----- | ----- |
| **Domain** | Projects |
| **Visibility** | Admin |
| **Summary** | Publish Project |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | ProjectResponse |

**Path Parameters**

- `project_id` — string

**Query Parameters**

None

**Notes**

Includes all publication statuses; soft delete on DELETE

#### 8. GET `/api/v1/public/projects`

| Field | Value |
| ----- | ----- |
| **Domain** | Projects |
| **Visibility** | Public |
| **Summary** | List Public Projects |
| **Authentication Required** | No |
| **Permissions / Roles** | None |
| **Pagination** | Offset Pagination |
| **Request Body** | None |
| **Response Body** | PublicProjectListResponse |

**Path Parameters**

None

**Query Parameters**

- `page` — integer, optional, default `1`
- `page_size` — integer, optional, default `20`
- `featured` — unknown, optional
- `project_type` — unknown, optional

**Notes**

Returns published projects only; soft-deleted excluded

#### 9. GET `/api/v1/public/projects/{slug}`

| Field | Value |
| ----- | ----- |
| **Domain** | Projects |
| **Visibility** | Public |
| **Summary** | Get Public Project By Slug |
| **Authentication Required** | No |
| **Permissions / Roles** | None |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | PublicProjectResponse |

**Path Parameters**

- `slug` — string

**Query Parameters**

None

**Notes**

Returns published projects only; soft-deleted excluded

#### 10. GET `/api/v1/public/projects/{slug}/related`

| Field | Value |
| ----- | ----- |
| **Domain** | Projects |
| **Visibility** | Public |
| **Summary** | Get Public Related Projects |
| **Authentication Required** | No |
| **Permissions / Roles** | None |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | PublicRelatedContentListResponse |

**Path Parameters**

- `slug` — string

**Query Parameters**

- `limit` — integer, optional, default `5`

**Notes**

Returns published projects only; soft-deleted excluded; Related content discovery

---
## Blog

**Endpoint count:** 20

**Capability summary:** Admin CRUD (posts, categories, tags), publish/archive, public list/detail, category/tag filters, related content

#### 1. POST `/api/v1/admin/blog/categories`

| Field | Value |
| ----- | ----- |
| **Domain** | Blog |
| **Visibility** | Admin |
| **Summary** | Create Blog Category |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | CreateBlogCategoryRequest |
| **Response Body** | BlogCategoryResponse |

**Path Parameters**

None

**Query Parameters**

None

**Notes**

Soft delete on DELETE

#### 2. GET `/api/v1/admin/blog/categories`

| Field | Value |
| ----- | ----- |
| **Domain** | Blog |
| **Visibility** | Admin |
| **Summary** | List Blog Categories |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | Offset Pagination |
| **Request Body** | None |
| **Response Body** | BlogCategoryListResponse |

**Path Parameters**

None

**Query Parameters**

- `page` — integer, optional, default `1`
- `page_size` — integer, optional, default `20`

**Notes**

Soft delete on DELETE

#### 3. GET `/api/v1/admin/blog/categories/{category_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Blog |
| **Visibility** | Admin |
| **Summary** | Get Blog Category |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | BlogCategoryResponse |

**Path Parameters**

- `category_id` — string

**Query Parameters**

None

**Notes**

Soft delete on DELETE

#### 4. PATCH `/api/v1/admin/blog/categories/{category_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Blog |
| **Visibility** | Admin |
| **Summary** | Update Blog Category |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | UpdateBlogCategoryRequest |
| **Response Body** | BlogCategoryResponse |

**Path Parameters**

- `category_id` — string

**Query Parameters**

None

**Notes**

Soft delete on DELETE

#### 5. DELETE `/api/v1/admin/blog/categories/{category_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Blog |
| **Visibility** | Admin |
| **Summary** | Delete Blog Category |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | 204 No Content |

**Path Parameters**

- `category_id` — string

**Query Parameters**

None

**Notes**

Soft delete on DELETE

#### 6. POST `/api/v1/admin/blog/posts`

| Field | Value |
| ----- | ----- |
| **Domain** | Blog |
| **Visibility** | Admin |
| **Summary** | Create Blog Post |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | CreateBlogPostRequest |
| **Response Body** | BlogPostResponse |

**Path Parameters**

None

**Query Parameters**

None

**Notes**

Includes all publication statuses; publish/archive workflow; soft delete on DELETE

#### 7. GET `/api/v1/admin/blog/posts`

| Field | Value |
| ----- | ----- |
| **Domain** | Blog |
| **Visibility** | Admin |
| **Summary** | List Blog Posts |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | Offset Pagination |
| **Request Body** | None |
| **Response Body** | BlogPostListResponse |

**Path Parameters**

None

**Query Parameters**

- `page` — integer, optional, default `1`
- `page_size` — integer, optional, default `20`

**Notes**

Includes all publication statuses; publish/archive workflow; soft delete on DELETE

#### 8. GET `/api/v1/admin/blog/posts/{blog_post_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Blog |
| **Visibility** | Admin |
| **Summary** | Get Blog Post |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | BlogPostResponse |

**Path Parameters**

- `blog_post_id` — string

**Query Parameters**

None

**Notes**

Includes all publication statuses; publish/archive workflow; soft delete on DELETE

#### 9. PATCH `/api/v1/admin/blog/posts/{blog_post_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Blog |
| **Visibility** | Admin |
| **Summary** | Update Blog Post |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | UpdateBlogPostRequest |
| **Response Body** | BlogPostResponse |

**Path Parameters**

- `blog_post_id` — string

**Query Parameters**

None

**Notes**

Includes all publication statuses; publish/archive workflow; soft delete on DELETE

#### 10. DELETE `/api/v1/admin/blog/posts/{blog_post_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Blog |
| **Visibility** | Admin |
| **Summary** | Delete Blog Post |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | 204 No Content |

**Path Parameters**

- `blog_post_id` — string

**Query Parameters**

None

**Notes**

Includes all publication statuses; publish/archive workflow; soft delete on DELETE

#### 11. POST `/api/v1/admin/blog/posts/{blog_post_id}/archive`

| Field | Value |
| ----- | ----- |
| **Domain** | Blog |
| **Visibility** | Admin |
| **Summary** | Archive Blog Post |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | BlogPostResponse |

**Path Parameters**

- `blog_post_id` — string

**Query Parameters**

None

**Notes**

Includes all publication statuses; publish/archive workflow; soft delete on DELETE

#### 12. POST `/api/v1/admin/blog/posts/{blog_post_id}/publish`

| Field | Value |
| ----- | ----- |
| **Domain** | Blog |
| **Visibility** | Admin |
| **Summary** | Publish Blog Post |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | BlogPostResponse |

**Path Parameters**

- `blog_post_id` — string

**Query Parameters**

None

**Notes**

Includes all publication statuses; publish/archive workflow; soft delete on DELETE

#### 13. POST `/api/v1/admin/blog/tags`

| Field | Value |
| ----- | ----- |
| **Domain** | Blog |
| **Visibility** | Admin |
| **Summary** | Create Blog Tag |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | CreateBlogTagRequest |
| **Response Body** | BlogTagResponse |

**Path Parameters**

None

**Query Parameters**

None

**Notes**

Soft delete on DELETE

#### 14. GET `/api/v1/admin/blog/tags`

| Field | Value |
| ----- | ----- |
| **Domain** | Blog |
| **Visibility** | Admin |
| **Summary** | List Blog Tags |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | Offset Pagination |
| **Request Body** | None |
| **Response Body** | BlogTagListResponse |

**Path Parameters**

None

**Query Parameters**

- `page` — integer, optional, default `1`
- `page_size` — integer, optional, default `20`

**Notes**

Soft delete on DELETE

#### 15. GET `/api/v1/admin/blog/tags/{tag_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Blog |
| **Visibility** | Admin |
| **Summary** | Get Blog Tag |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | BlogTagResponse |

**Path Parameters**

- `tag_id` — string

**Query Parameters**

None

**Notes**

Soft delete on DELETE

#### 16. PATCH `/api/v1/admin/blog/tags/{tag_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Blog |
| **Visibility** | Admin |
| **Summary** | Update Blog Tag |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | UpdateBlogTagRequest |
| **Response Body** | BlogTagResponse |

**Path Parameters**

- `tag_id` — string

**Query Parameters**

None

**Notes**

Soft delete on DELETE

#### 17. DELETE `/api/v1/admin/blog/tags/{tag_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Blog |
| **Visibility** | Admin |
| **Summary** | Delete Blog Tag |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | 204 No Content |

**Path Parameters**

- `tag_id` — string

**Query Parameters**

None

**Notes**

Soft delete on DELETE

#### 18. GET `/api/v1/public/blog`

| Field | Value |
| ----- | ----- |
| **Domain** | Blog |
| **Visibility** | Public |
| **Summary** | List Public Blog Posts |
| **Authentication Required** | No |
| **Permissions / Roles** | None |
| **Pagination** | Offset Pagination |
| **Request Body** | None |
| **Response Body** | PublicBlogPostListResponse |

**Path Parameters**

None

**Query Parameters**

- `page` — integer, optional, default `1`
- `page_size` — integer, optional, default `20`
- `featured` — unknown, optional
- `category` — unknown, optional
- `tag` — unknown, optional

**Notes**

Returns published blog posts only; soft-deleted excluded

#### 19. GET `/api/v1/public/blog/{slug}`

| Field | Value |
| ----- | ----- |
| **Domain** | Blog |
| **Visibility** | Public |
| **Summary** | Get Public Blog Post By Slug |
| **Authentication Required** | No |
| **Permissions / Roles** | None |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | PublicBlogPostResponse |

**Path Parameters**

- `slug` — string

**Query Parameters**

None

**Notes**

Returns published blog posts only; soft-deleted excluded

#### 20. GET `/api/v1/public/blog/{slug}/related`

| Field | Value |
| ----- | ----- |
| **Domain** | Blog |
| **Visibility** | Public |
| **Summary** | Get Public Related Blog Posts |
| **Authentication Required** | No |
| **Permissions / Roles** | None |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | PublicRelatedContentListResponse |

**Path Parameters**

- `slug` — string

**Query Parameters**

- `limit` — integer, optional, default `5`

**Notes**

Returns published blog posts only; soft-deleted excluded; Related content discovery

---
## Architecture

**Endpoint count:** 10

**Capability summary:** Admin CRUD, publish/archive, public list/detail, featured filter, related content

#### 1. POST `/api/v1/admin/architecture`

| Field | Value |
| ----- | ----- |
| **Domain** | Architecture |
| **Visibility** | Admin |
| **Summary** | Create Architecture Entry |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | CreateArchitectureEntryRequest |
| **Response Body** | ArchitectureEntryResponse |

**Path Parameters**

None

**Query Parameters**

None

**Notes**

Includes all publication statuses; publish/archive workflow; soft delete on DELETE

#### 2. GET `/api/v1/admin/architecture`

| Field | Value |
| ----- | ----- |
| **Domain** | Architecture |
| **Visibility** | Admin |
| **Summary** | List Architecture Entries |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | Offset Pagination |
| **Request Body** | None |
| **Response Body** | ArchitectureEntryListResponse |

**Path Parameters**

None

**Query Parameters**

- `page` — integer, optional, default `1`
- `page_size` — integer, optional, default `20`

**Notes**

Includes all publication statuses; publish/archive workflow; soft delete on DELETE

#### 3. GET `/api/v1/admin/architecture/{architecture_entry_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Architecture |
| **Visibility** | Admin |
| **Summary** | Get Architecture Entry |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | ArchitectureEntryResponse |

**Path Parameters**

- `architecture_entry_id` — string

**Query Parameters**

None

**Notes**

Includes all publication statuses; publish/archive workflow; soft delete on DELETE

#### 4. PATCH `/api/v1/admin/architecture/{architecture_entry_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Architecture |
| **Visibility** | Admin |
| **Summary** | Update Architecture Entry |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | UpdateArchitectureEntryRequest |
| **Response Body** | ArchitectureEntryResponse |

**Path Parameters**

- `architecture_entry_id` — string

**Query Parameters**

None

**Notes**

Includes all publication statuses; publish/archive workflow; soft delete on DELETE

#### 5. DELETE `/api/v1/admin/architecture/{architecture_entry_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Architecture |
| **Visibility** | Admin |
| **Summary** | Delete Architecture Entry |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | 204 No Content |

**Path Parameters**

- `architecture_entry_id` — string

**Query Parameters**

None

**Notes**

Includes all publication statuses; publish/archive workflow; soft delete on DELETE

#### 6. POST `/api/v1/admin/architecture/{architecture_entry_id}/archive`

| Field | Value |
| ----- | ----- |
| **Domain** | Architecture |
| **Visibility** | Admin |
| **Summary** | Archive Architecture Entry |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | ArchitectureEntryResponse |

**Path Parameters**

- `architecture_entry_id` — string

**Query Parameters**

None

**Notes**

Includes all publication statuses; publish/archive workflow; soft delete on DELETE

#### 7. POST `/api/v1/admin/architecture/{architecture_entry_id}/publish`

| Field | Value |
| ----- | ----- |
| **Domain** | Architecture |
| **Visibility** | Admin |
| **Summary** | Publish Architecture Entry |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | ArchitectureEntryResponse |

**Path Parameters**

- `architecture_entry_id` — string

**Query Parameters**

None

**Notes**

Includes all publication statuses; publish/archive workflow; soft delete on DELETE

#### 8. GET `/api/v1/public/architecture`

| Field | Value |
| ----- | ----- |
| **Domain** | Architecture |
| **Visibility** | Public |
| **Summary** | List Public Architecture Entries |
| **Authentication Required** | No |
| **Permissions / Roles** | None |
| **Pagination** | Offset Pagination |
| **Request Body** | None |
| **Response Body** | PublicArchitectureEntryListResponse |

**Path Parameters**

None

**Query Parameters**

- `page` — integer, optional, default `1`
- `page_size` — integer, optional, default `20`
- `featured` — unknown, optional

**Notes**

Returns published architecture entries only; soft-deleted excluded

#### 9. GET `/api/v1/public/architecture/{slug}`

| Field | Value |
| ----- | ----- |
| **Domain** | Architecture |
| **Visibility** | Public |
| **Summary** | Get Public Architecture Entry By Slug |
| **Authentication Required** | No |
| **Permissions / Roles** | None |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | PublicArchitectureEntryResponse |

**Path Parameters**

- `slug` — string

**Query Parameters**

None

**Notes**

Returns published architecture entries only; soft-deleted excluded

#### 10. GET `/api/v1/public/architecture/{slug}/related`

| Field | Value |
| ----- | ----- |
| **Domain** | Architecture |
| **Visibility** | Public |
| **Summary** | Get Public Related Architecture Entries |
| **Authentication Required** | No |
| **Permissions / Roles** | None |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | PublicRelatedContentListResponse |

**Path Parameters**

- `slug` — string

**Query Parameters**

- `limit` — integer, optional, default `5`

**Notes**

Returns published architecture entries only; soft-deleted excluded; Related content discovery

---
## AI Showcase

**Endpoint count:** 10

**Capability summary:** Admin CRUD, publish/archive, public list/detail, featured filter, related content

#### 1. POST `/api/v1/admin/ai-showcase`

| Field | Value |
| ----- | ----- |
| **Domain** | AI Showcase |
| **Visibility** | Admin |
| **Summary** | Create Ai Showcase Entry |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | CreateAiShowcaseEntryRequest |
| **Response Body** | AiShowcaseEntryResponse |

**Path Parameters**

None

**Query Parameters**

None

**Notes**

Includes all publication statuses; publish/archive workflow; soft delete on DELETE

#### 2. GET `/api/v1/admin/ai-showcase`

| Field | Value |
| ----- | ----- |
| **Domain** | AI Showcase |
| **Visibility** | Admin |
| **Summary** | List Ai Showcase Entries |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | Offset Pagination |
| **Request Body** | None |
| **Response Body** | AiShowcaseEntryListResponse |

**Path Parameters**

None

**Query Parameters**

- `page` — integer, optional, default `1`
- `page_size` — integer, optional, default `20`

**Notes**

Includes all publication statuses; publish/archive workflow; soft delete on DELETE

#### 3. GET `/api/v1/admin/ai-showcase/{ai_showcase_entry_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | AI Showcase |
| **Visibility** | Admin |
| **Summary** | Get Ai Showcase Entry |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | AiShowcaseEntryResponse |

**Path Parameters**

- `ai_showcase_entry_id` — string

**Query Parameters**

None

**Notes**

Includes all publication statuses; publish/archive workflow; soft delete on DELETE

#### 4. PATCH `/api/v1/admin/ai-showcase/{ai_showcase_entry_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | AI Showcase |
| **Visibility** | Admin |
| **Summary** | Update Ai Showcase Entry |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | UpdateAiShowcaseEntryRequest |
| **Response Body** | AiShowcaseEntryResponse |

**Path Parameters**

- `ai_showcase_entry_id` — string

**Query Parameters**

None

**Notes**

Includes all publication statuses; publish/archive workflow; soft delete on DELETE

#### 5. DELETE `/api/v1/admin/ai-showcase/{ai_showcase_entry_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | AI Showcase |
| **Visibility** | Admin |
| **Summary** | Delete Ai Showcase Entry |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | 204 No Content |

**Path Parameters**

- `ai_showcase_entry_id` — string

**Query Parameters**

None

**Notes**

Includes all publication statuses; publish/archive workflow; soft delete on DELETE

#### 6. POST `/api/v1/admin/ai-showcase/{ai_showcase_entry_id}/archive`

| Field | Value |
| ----- | ----- |
| **Domain** | AI Showcase |
| **Visibility** | Admin |
| **Summary** | Archive Ai Showcase Entry |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | AiShowcaseEntryResponse |

**Path Parameters**

- `ai_showcase_entry_id` — string

**Query Parameters**

None

**Notes**

Includes all publication statuses; publish/archive workflow; soft delete on DELETE

#### 7. POST `/api/v1/admin/ai-showcase/{ai_showcase_entry_id}/publish`

| Field | Value |
| ----- | ----- |
| **Domain** | AI Showcase |
| **Visibility** | Admin |
| **Summary** | Publish Ai Showcase Entry |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | AiShowcaseEntryResponse |

**Path Parameters**

- `ai_showcase_entry_id` — string

**Query Parameters**

None

**Notes**

Includes all publication statuses; publish/archive workflow; soft delete on DELETE

#### 8. GET `/api/v1/public/ai`

| Field | Value |
| ----- | ----- |
| **Domain** | AI Showcase |
| **Visibility** | Public |
| **Summary** | List Public Ai Showcase Entries |
| **Authentication Required** | No |
| **Permissions / Roles** | None |
| **Pagination** | Offset Pagination |
| **Request Body** | None |
| **Response Body** | PublicAiShowcaseEntryListResponse |

**Path Parameters**

None

**Query Parameters**

- `page` — integer, optional, default `1`
- `page_size` — integer, optional, default `20`
- `featured` — unknown, optional

**Notes**

Returns published AI showcase entries only; soft-deleted excluded

#### 9. GET `/api/v1/public/ai/{slug}`

| Field | Value |
| ----- | ----- |
| **Domain** | AI Showcase |
| **Visibility** | Public |
| **Summary** | Get Public Ai Showcase Entry By Slug |
| **Authentication Required** | No |
| **Permissions / Roles** | None |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | PublicAiShowcaseEntryResponse |

**Path Parameters**

- `slug` — string

**Query Parameters**

None

**Notes**

Returns published AI showcase entries only; soft-deleted excluded

#### 10. GET `/api/v1/public/ai/{slug}/related`

| Field | Value |
| ----- | ----- |
| **Domain** | AI Showcase |
| **Visibility** | Public |
| **Summary** | Get Public Related Ai Showcase Entries |
| **Authentication Required** | No |
| **Permissions / Roles** | None |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | PublicRelatedContentListResponse |

**Path Parameters**

- `slug` — string

**Query Parameters**

- `limit` — integer, optional, default `5`

**Notes**

Returns published AI showcase entries only; soft-deleted excluded; Related content discovery

---
## Technologies

**Endpoint count:** 5

**Capability summary:** Admin CRUD only; soft delete

#### 1. POST `/api/v1/admin/technologies`

| Field | Value |
| ----- | ----- |
| **Domain** | Technologies |
| **Visibility** | Admin |
| **Summary** | Create Technology |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | CreateTechnologyRequest |
| **Response Body** | TechnologyResponse |

**Path Parameters**

None

**Query Parameters**

None

**Notes**

Soft delete on DELETE

#### 2. GET `/api/v1/admin/technologies`

| Field | Value |
| ----- | ----- |
| **Domain** | Technologies |
| **Visibility** | Admin |
| **Summary** | List Technologies |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | Offset Pagination |
| **Request Body** | None |
| **Response Body** | TechnologyListResponse |

**Path Parameters**

None

**Query Parameters**

- `page` — integer, optional, default `1`
- `page_size` — integer, optional, default `20`

**Notes**

Soft delete on DELETE

#### 3. GET `/api/v1/admin/technologies/{technology_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Technologies |
| **Visibility** | Admin |
| **Summary** | Get Technology |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | TechnologyResponse |

**Path Parameters**

- `technology_id` — string

**Query Parameters**

None

**Notes**

Soft delete on DELETE

#### 4. PATCH `/api/v1/admin/technologies/{technology_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Technologies |
| **Visibility** | Admin |
| **Summary** | Update Technology |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | UpdateTechnologyRequest |
| **Response Body** | TechnologyResponse |

**Path Parameters**

- `technology_id` — string

**Query Parameters**

None

**Notes**

Soft delete on DELETE

#### 5. DELETE `/api/v1/admin/technologies/{technology_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Technologies |
| **Visibility** | Admin |
| **Summary** | Delete Technology |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | 204 No Content |

**Path Parameters**

- `technology_id` — string

**Query Parameters**

None

**Notes**

Soft delete on DELETE

---
## Experience

**Endpoint count:** 5

**Capability summary:** Admin CRUD only

#### 1. POST `/api/v1/admin/experiences`

| Field | Value |
| ----- | ----- |
| **Domain** | Experience |
| **Visibility** | Admin |
| **Summary** | Create Experience |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | CreateExperienceRequest |
| **Response Body** | ExperienceResponse |

**Path Parameters**

None

**Query Parameters**

None

**Notes**

Hard delete (no soft delete on experience entries)

#### 2. GET `/api/v1/admin/experiences`

| Field | Value |
| ----- | ----- |
| **Domain** | Experience |
| **Visibility** | Admin |
| **Summary** | List Experiences |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | Offset Pagination |
| **Request Body** | None |
| **Response Body** | ExperienceListResponse |

**Path Parameters**

None

**Query Parameters**

- `page` — integer, optional, default `1`
- `page_size` — integer, optional, default `20`

**Notes**

Hard delete (no soft delete on experience entries)

#### 3. GET `/api/v1/admin/experiences/{experience_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Experience |
| **Visibility** | Admin |
| **Summary** | Get Experience |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | ExperienceResponse |

**Path Parameters**

- `experience_id` — string

**Query Parameters**

None

**Notes**

Hard delete (no soft delete on experience entries)

#### 4. PATCH `/api/v1/admin/experiences/{experience_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Experience |
| **Visibility** | Admin |
| **Summary** | Update Experience |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | UpdateExperienceRequest |
| **Response Body** | ExperienceResponse |

**Path Parameters**

- `experience_id` — string

**Query Parameters**

None

**Notes**

Hard delete (no soft delete on experience entries)

#### 5. DELETE `/api/v1/admin/experiences/{experience_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Experience |
| **Visibility** | Admin |
| **Summary** | Delete Experience |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | 204 No Content |

**Path Parameters**

- `experience_id` — string

**Query Parameters**

None

**Notes**

Hard delete (no soft delete on experience entries)

---
## Services

**Endpoint count:** 5

**Capability summary:** Admin CRUD only; display_order and is_active

#### 1. POST `/api/v1/admin/services`

| Field | Value |
| ----- | ----- |
| **Domain** | Services |
| **Visibility** | Admin |
| **Summary** | Create Service |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | CreateServiceRequest |
| **Response Body** | ServiceResponse |

**Path Parameters**

None

**Query Parameters**

None

**Notes**

No soft delete field on domain

#### 2. GET `/api/v1/admin/services`

| Field | Value |
| ----- | ----- |
| **Domain** | Services |
| **Visibility** | Admin |
| **Summary** | List Services |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | Offset Pagination |
| **Request Body** | None |
| **Response Body** | ServiceListResponse |

**Path Parameters**

None

**Query Parameters**

- `page` — integer, optional, default `1`
- `page_size` — integer, optional, default `20`

**Notes**

No soft delete field on domain

#### 3. GET `/api/v1/admin/services/{service_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Services |
| **Visibility** | Admin |
| **Summary** | Get Service |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | ServiceResponse |

**Path Parameters**

- `service_id` — string

**Query Parameters**

None

**Notes**

No soft delete field on domain

#### 4. PATCH `/api/v1/admin/services/{service_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Services |
| **Visibility** | Admin |
| **Summary** | Update Service |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | UpdateServiceRequest |
| **Response Body** | ServiceResponse |

**Path Parameters**

- `service_id` — string

**Query Parameters**

None

**Notes**

No soft delete field on domain

#### 5. DELETE `/api/v1/admin/services/{service_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Services |
| **Visibility** | Admin |
| **Summary** | Delete Service |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | 204 No Content |

**Path Parameters**

- `service_id` — string

**Query Parameters**

None

**Notes**

No soft delete field on domain

---
## Certifications

**Endpoint count:** 5

**Capability summary:** Admin CRUD only; is_featured

#### 1. POST `/api/v1/admin/certifications`

| Field | Value |
| ----- | ----- |
| **Domain** | Certifications |
| **Visibility** | Admin |
| **Summary** | Create Certification |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | CreateCertificationRequest |
| **Response Body** | CertificationResponse |

**Path Parameters**

None

**Query Parameters**

None

**Notes**

Hard delete

#### 2. GET `/api/v1/admin/certifications`

| Field | Value |
| ----- | ----- |
| **Domain** | Certifications |
| **Visibility** | Admin |
| **Summary** | List Certifications |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | Offset Pagination |
| **Request Body** | None |
| **Response Body** | CertificationListResponse |

**Path Parameters**

None

**Query Parameters**

- `page` — integer, optional, default `1`
- `page_size` — integer, optional, default `20`

**Notes**

Hard delete

#### 3. GET `/api/v1/admin/certifications/{certification_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Certifications |
| **Visibility** | Admin |
| **Summary** | Get Certification |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | CertificationResponse |

**Path Parameters**

- `certification_id` — string

**Query Parameters**

None

**Notes**

Hard delete

#### 4. PATCH `/api/v1/admin/certifications/{certification_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Certifications |
| **Visibility** | Admin |
| **Summary** | Update Certification |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | UpdateCertificationRequest |
| **Response Body** | CertificationResponse |

**Path Parameters**

- `certification_id` — string

**Query Parameters**

None

**Notes**

Hard delete

#### 5. DELETE `/api/v1/admin/certifications/{certification_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Certifications |
| **Visibility** | Admin |
| **Summary** | Delete Certification |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | 204 No Content |

**Path Parameters**

- `certification_id` — string

**Query Parameters**

None

**Notes**

Hard delete

---
## Media

**Endpoint count:** 2

**Capability summary:** Admin upload (multipart) and binary stream retrieval

#### 1. POST `/api/v1/admin/media`

| Field | Value |
| ----- | ----- |
| **Domain** | Media |
| **Visibility** | Admin |
| **Summary** | Upload Media |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | Body_upload_media_api_v1_admin_media_post |
| **Response Body** | UploadMediaResponse |

**Path Parameters**

None

**Query Parameters**

None

**Notes**

Upload via multipart/form-data; GET returns binary stream (no JSON response model)

#### 2. GET `/api/v1/admin/media/{media_id}`

| Field | Value |
| ----- | ----- |
| **Domain** | Media |
| **Visibility** | Admin |
| **Summary** | Get Media |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | None |

**Path Parameters**

- `media_id` — string

**Query Parameters**

None

**Notes**

Upload via multipart/form-data; GET returns binary stream (no JSON response model)

---
## Messages

**Endpoint count:** 0

**Capability summary:** Not implemented. No contact/messages module or router registered in `src/main.py`.

No endpoints.

---
## Settings

**Endpoint count:** 4

**Capability summary:** Admin read/update site settings and home config (singleton)

#### 1. GET `/api/v1/admin/configuration/home`

| Field | Value |
| ----- | ----- |
| **Domain** | Settings |
| **Visibility** | Admin |
| **Summary** | Get Home Config |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | HomeConfigResponse |

**Path Parameters**

None

**Query Parameters**

None

**Notes**

Singleton site settings and home config

#### 2. PUT `/api/v1/admin/configuration/home`

| Field | Value |
| ----- | ----- |
| **Domain** | Settings |
| **Visibility** | Admin |
| **Summary** | Update Home Config |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | UpdateHomeConfigRequest |
| **Response Body** | HomeConfigResponse |

**Path Parameters**

None

**Query Parameters**

None

**Notes**

Singleton site settings and home config

#### 3. GET `/api/v1/admin/configuration/site-settings`

| Field | Value |
| ----- | ----- |
| **Domain** | Settings |
| **Visibility** | Admin |
| **Summary** | Get Site Settings |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | SiteSettingsResponse |

**Path Parameters**

None

**Query Parameters**

None

**Notes**

Singleton site settings and home config

#### 4. PUT `/api/v1/admin/configuration/site-settings`

| Field | Value |
| ----- | ----- |
| **Domain** | Settings |
| **Visibility** | Admin |
| **Summary** | Update Site Settings |
| **Authentication Required** | Yes |
| **Permissions / Roles** | superadmin, admin, editor (via `require_content_access`, `require_media_access`, or `require_configuration_access`) |
| **Pagination** | None |
| **Request Body** | UpdateSiteSettingsRequest |
| **Response Body** | SiteSettingsResponse |

**Path Parameters**

None

**Query Parameters**

None

**Notes**

Singleton site settings and home config

---
## Search

**Endpoint count:** 1

**Capability summary:** Cross-type full-text search with content type and featured filters

#### 1. GET `/api/v1/public/search`

| Field | Value |
| ----- | ----- |
| **Domain** | Search |
| **Visibility** | Public |
| **Summary** | Public Search |
| **Authentication Required** | No |
| **Permissions / Roles** | None |
| **Pagination** | Offset Pagination |
| **Request Body** | None |
| **Response Body** | PublicSearchListResponse |

**Path Parameters**

None

**Query Parameters**

- `q` — string, required
- `page` — integer, optional, default `1`
- `page_size` — integer, optional, default `20`
- `content_types` — unknown, optional
- `featured_only` — boolean, optional, default `False`

**Notes**

PostgreSQL full-text search across project, blog, architecture, ai_showcase

---
## Discovery

**Endpoint count:** 4

**Capability summary:** Related content discovery via manual links and similarity scoring. Endpoints are registered on public content routers (not a separate router).

#### 1. GET `/api/v1/public/ai/{slug}/related`

| Field | Value |
| ----- | ----- |
| **Domain** | AI Showcase |
| **Visibility** | Public |
| **Summary** | Get Public Related Ai Showcase Entries |
| **Authentication Required** | No |
| **Permissions / Roles** | None |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | PublicRelatedContentListResponse |

**Path Parameters**

- `slug` — string

**Query Parameters**

- `limit` — integer, optional, default `5`

**Notes**

Returns published AI showcase entries only; soft-deleted excluded; Related content discovery

#### 2. GET `/api/v1/public/architecture/{slug}/related`

| Field | Value |
| ----- | ----- |
| **Domain** | Architecture |
| **Visibility** | Public |
| **Summary** | Get Public Related Architecture Entries |
| **Authentication Required** | No |
| **Permissions / Roles** | None |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | PublicRelatedContentListResponse |

**Path Parameters**

- `slug` — string

**Query Parameters**

- `limit` — integer, optional, default `5`

**Notes**

Returns published architecture entries only; soft-deleted excluded; Related content discovery

#### 3. GET `/api/v1/public/blog/{slug}/related`

| Field | Value |
| ----- | ----- |
| **Domain** | Blog |
| **Visibility** | Public |
| **Summary** | Get Public Related Blog Posts |
| **Authentication Required** | No |
| **Permissions / Roles** | None |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | PublicRelatedContentListResponse |

**Path Parameters**

- `slug` — string

**Query Parameters**

- `limit` — integer, optional, default `5`

**Notes**

Returns published blog posts only; soft-deleted excluded; Related content discovery

#### 4. GET `/api/v1/public/projects/{slug}/related`

| Field | Value |
| ----- | ----- |
| **Domain** | Projects |
| **Visibility** | Public |
| **Summary** | Get Public Related Projects |
| **Authentication Required** | No |
| **Permissions / Roles** | None |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | PublicRelatedContentListResponse |

**Path Parameters**

- `slug` — string

**Query Parameters**

- `limit` — integer, optional, default `5`

**Notes**

Returns published projects only; soft-deleted excluded; Related content discovery

---
## Health

**Endpoint count:** 1

**Capability summary:** Database and Redis health check

#### 1. GET `/health`

| Field | Value |
| ----- | ----- |
| **Domain** | Health |
| **Visibility** | Internal |
| **Summary** | Get Health |
| **Authentication Required** | No |
| **Permissions / Roles** | None |
| **Pagination** | None |
| **Request Body** | None |
| **Response Body** | HealthResponse |

**Path Parameters**

None

**Query Parameters**

None

**Notes**

Checks database and Redis connectivity

---
## Observability

**Endpoint count:** 0

**Capability summary:** Not exposed via HTTP API. Observability is implemented as middleware (`RequestContextMiddleware`, `RequestLoggingMiddleware`, `ExceptionReportingMiddleware`) only.

No endpoints.

---
## Additional Domains

**Endpoint count:** 0

No endpoints registered outside the domains listed above. All implemented routes are covered under Authentication, Projects, Blog, Architecture, AI Showcase, Technologies, Experience, Services, Certifications, Media, Settings, Search, Discovery, and Health.

---
## Final Statistics

| Metric | Count |
| ------ | ----- |
| Total Domains (with endpoints) | 13 |
| Total Endpoints | 82 |
| Public Endpoints | 15 |
| Admin Endpoints | 64 |
| Authenticated User Endpoints (non-admin) | 2 |
| Internal Endpoints | 1 |

### Endpoint breakdown by HTTP method

- **GET:** 38
- **POST:** 22
- **PUT:** 2
- **PATCH:** 10
- **DELETE:** 10

### Registered routers (`src/main.py`)

- `health_router`
- `auth_router`
- `admin_media_router`
- `admin_technology_router`
- `admin_service_router`
- `admin_experience_router`
- `admin_certification_router`
- `admin_project_router`
- `admin_blog_category_router`
- `admin_blog_tag_router`
- `admin_blog_post_router`
- `admin_architecture_router`
- `admin_ai_showcase_router`
- `admin_configuration_router`
- `public_project_router`
- `public_blog_post_router`
- `public_architecture_router`
- `public_ai_showcase_router`
- `public_search_router`

---

*Generated from `app.openapi()` and router source. No code was modified.*