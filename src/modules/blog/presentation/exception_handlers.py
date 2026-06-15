from fastapi import Request
from fastapi.responses import JSONResponse

from modules.blog.application.exceptions.blog_application_errors import (
    BlogApplicationError,
    BlogCategoryNotFoundError,
    BlogPostNotFoundError,
    BlogTagNotFoundError,
    CategoryReferenceNotFoundError,
    InvalidBlogCategoryOperationError,
    InvalidBlogPostOperationError,
    InvalidBlogTagOperationError,
    MediaReferenceNotFoundError,
    RelatedBlogPostReferenceNotFoundError,
    TagReferenceNotFoundError,
    TechnologyReferenceNotFoundError,
)
from modules.blog.domain.exceptions.blog_errors import (
    DuplicateBlogCategorySlugError,
    DuplicateBlogPostSlugError,
    DuplicateBlogPostTagError,
    DuplicateBlogPostTechnologyError,
    DuplicateBlogTagSlugError,
    DuplicateRelatedBlogPostError,
    SelfRelatedBlogPostError,
)


def register_blog_exception_handlers(app) -> None:
    @app.exception_handler(BlogCategoryNotFoundError)
    async def handle_blog_category_not_found(
        _request: Request,
        exc: BlogCategoryNotFoundError,
    ) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(BlogTagNotFoundError)
    async def handle_blog_tag_not_found(
        _request: Request,
        exc: BlogTagNotFoundError,
    ) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(BlogPostNotFoundError)
    async def handle_blog_post_not_found(
        _request: Request,
        exc: BlogPostNotFoundError,
    ) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(CategoryReferenceNotFoundError)
    async def handle_category_reference_not_found(
        _request: Request,
        exc: CategoryReferenceNotFoundError,
    ) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(TagReferenceNotFoundError)
    async def handle_tag_reference_not_found(
        _request: Request,
        exc: TagReferenceNotFoundError,
    ) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(MediaReferenceNotFoundError)
    async def handle_media_reference_not_found(
        _request: Request,
        exc: MediaReferenceNotFoundError,
    ) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(TechnologyReferenceNotFoundError)
    async def handle_technology_reference_not_found(
        _request: Request,
        exc: TechnologyReferenceNotFoundError,
    ) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(RelatedBlogPostReferenceNotFoundError)
    async def handle_related_blog_post_reference_not_found(
        _request: Request,
        exc: RelatedBlogPostReferenceNotFoundError,
    ) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(InvalidBlogCategoryOperationError)
    async def handle_invalid_blog_category_operation(
        _request: Request,
        exc: InvalidBlogCategoryOperationError,
    ) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(InvalidBlogTagOperationError)
    async def handle_invalid_blog_tag_operation(
        _request: Request,
        exc: InvalidBlogTagOperationError,
    ) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(InvalidBlogPostOperationError)
    async def handle_invalid_blog_post_operation(
        _request: Request,
        exc: InvalidBlogPostOperationError,
    ) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(DuplicateBlogCategorySlugError)
    async def handle_duplicate_blog_category_slug(
        _request: Request,
        exc: DuplicateBlogCategorySlugError,
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(DuplicateBlogTagSlugError)
    async def handle_duplicate_blog_tag_slug(
        _request: Request,
        exc: DuplicateBlogTagSlugError,
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(DuplicateBlogPostSlugError)
    async def handle_duplicate_blog_post_slug(
        _request: Request,
        exc: DuplicateBlogPostSlugError,
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(DuplicateBlogPostTechnologyError)
    async def handle_duplicate_blog_post_technology(
        _request: Request,
        exc: DuplicateBlogPostTechnologyError,
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(DuplicateBlogPostTagError)
    async def handle_duplicate_blog_post_tag(
        _request: Request,
        exc: DuplicateBlogPostTagError,
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(DuplicateRelatedBlogPostError)
    async def handle_duplicate_related_blog_post(
        _request: Request,
        exc: DuplicateRelatedBlogPostError,
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(SelfRelatedBlogPostError)
    async def handle_self_related_blog_post(
        _request: Request,
        exc: SelfRelatedBlogPostError,
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(BlogApplicationError)
    async def handle_blog_application_error(
        _request: Request,
        exc: BlogApplicationError,
    ) -> JSONResponse:
        return JSONResponse(status_code=400, content={"detail": str(exc)})
