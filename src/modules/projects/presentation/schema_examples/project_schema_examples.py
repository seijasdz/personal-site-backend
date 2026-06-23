"""OpenAPI schema examples for project request/response models."""

CREATE_PROJECT_REQUEST_EXAMPLE = {
    "title": "CMD Portfolio Platform",
    "slug": "cmd-portfolio-platform",
    "summary": "Headless CMS and portfolio platform for self-service content publishing.",
    "description": "Full-stack portfolio platform with admin and public APIs.",
    "project_type": "professional",
    "challenge": (
        "Portfolio content required manual code changes for every update "
        "and lacked centralized management."
    ),
    "solution": (
        "Implemented a headless CMS architecture using FastAPI, PostgreSQL, "
        "Redis, and Next.js with public and administrative APIs."
    ),
    "outcome": (
        "Publishing became self-service and content updates no longer required deployments."
    ),
    "architecture_notes": (
        "Frontend communicates through a typed API client. Redis provides caching. "
        "PostgreSQL stores content entities."
    ),
    "snapshot": [
        {"label": "Role", "value": "Lead Engineer"},
        {"label": "Duration", "value": "4 Months"},
        {"label": "Team Size", "value": "1"},
        {"label": "Status", "value": "Production"},
    ],
    "metrics": [
        {"label": "Monthly Users", "value": "2500+"},
        {"label": "API Requests", "value": "1.2M"},
        {"label": "Latency", "value": "80ms"},
    ],
    "gallery_media": [
        {
            "media_id": "00000000-0000-7000-8000-000000000001",
            "display_order": 1,
        },
        {
            "media_id": "00000000-0000-7000-8000-000000000002",
            "display_order": 2,
        },
    ],
    "links": [
        {
            "label": "Live Demo",
            "url": "https://example.com",
            "type": "demo",
        },
        {
            "label": "Source Code",
            "url": "https://github.com/example/cmd-portfolio",
            "type": "github",
        },
    ],
}

PROJECT_RESPONSE_EXAMPLE = {
    "project_id": "00000000-0000-7000-8000-000000000010",
    "title": "CMD Portfolio Platform",
    "slug": "cmd-portfolio-platform",
    "summary": "Headless CMS and portfolio platform for self-service content publishing.",
    "description": "Full-stack portfolio platform with admin and public APIs.",
    "project_type": "professional",
    "publication_status": "published",
    "is_featured": True,
    "publish_at": None,
    "seo_meta": {
        "title": "CMD Portfolio Platform",
        "description": "Engineering portfolio and CMS platform.",
        "keywords": "portfolio,fastapi,nextjs",
        "og_image": "",
    },
    "cover_media_id": "00000000-0000-7000-8000-000000000003",
    "gallery_media": [
        {
            "media_id": "00000000-0000-7000-8000-000000000001",
            "display_order": 1,
        }
    ],
    "snapshot": [
        {"label": "Role", "value": "Lead Engineer"},
        {"label": "Duration", "value": "4 Months"},
    ],
    "challenge": (
        "Portfolio content required manual code changes for every update "
        "and lacked centralized management."
    ),
    "solution": (
        "Implemented a headless CMS architecture using FastAPI, PostgreSQL, "
        "Redis, and Next.js."
    ),
    "outcome": "Publishing became self-service.",
    "architecture_notes": "PostgreSQL stores content entities.",
    "metrics": [
        {"label": "Monthly Users", "value": "2500+"},
        {"label": "Latency", "value": "80ms"},
    ],
    "links": [
        {
            "label": "Live Demo",
            "url": "https://example.com",
            "type": "demo",
        }
    ],
    "technologies": [],
    "related_projects": [],
    "created_by": "00000000-0000-7000-8000-000000000020",
    "updated_by": "00000000-0000-7000-8000-000000000020",
    "created_at": "2026-01-01T00:00:00Z",
    "updated_at": "2026-01-15T00:00:00Z",
}

PUBLIC_PROJECT_RESPONSE_EXAMPLE = {
    "id": "00000000-0000-7000-8000-000000000010",
    "title": "CMD Portfolio Platform",
    "slug": "cmd-portfolio-platform",
    "summary": "Headless CMS and portfolio platform for self-service content publishing.",
    "description": "Full-stack portfolio platform with admin and public APIs.",
    "project_type": "professional",
    "is_featured": True,
    "publish_at": None,
    "seo_meta": {
        "title": "CMD Portfolio Platform",
        "description": "Engineering portfolio and CMS platform.",
        "keywords": "portfolio,fastapi,nextjs",
        "og_image": "",
    },
    "cover_media_id": "00000000-0000-7000-8000-000000000003",
    "gallery_media": [
        {
            "media_id": "00000000-0000-7000-8000-000000000001",
            "display_order": 1,
        }
    ],
    "snapshot": [{"label": "Role", "value": "Lead Engineer"}],
    "challenge": "Portfolio content required manual code changes for every update.",
    "solution": "Implemented a headless CMS architecture using FastAPI and PostgreSQL.",
    "outcome": "Publishing became self-service.",
    "architecture_notes": "PostgreSQL stores content entities.",
    "metrics": [{"label": "Monthly Users", "value": "2500+"}],
    "links": [
        {
            "label": "Live Demo",
            "url": "https://example.com",
            "type": "demo",
        }
    ],
    "technologies": [],
    "created_at": "2026-01-01T00:00:00Z",
    "updated_at": "2026-01-15T00:00:00Z",
}
