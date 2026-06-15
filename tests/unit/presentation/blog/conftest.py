from uuid import uuid4

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from modules.auth.domain.enums.user_role import UserRole
from modules.auth.presentation.dependencies.authentication import get_current_user
from modules.auth.presentation.exception_handlers import (
    register_auth_exception_handlers,
)
from modules.auth.presentation.models.current_user import CurrentUser
from modules.blog.application.commands.blog_category_commands import (
    CreateBlogCategoryCommand,
)
from modules.blog.application.commands.blog_post_commands import CreateBlogPostCommand
from modules.blog.application.commands.blog_tag_commands import CreateBlogTagCommand
from modules.blog.application.dto.blog_category_results import BlogCategoryResult
from modules.blog.application.dto.blog_post_results import BlogPostResult
from modules.blog.application.dto.blog_tag_results import BlogTagResult
from modules.blog.application.queries.blog_category_queries import (
    GetBlogCategoryQuery,
    ListBlogCategoriesQuery,
)
from modules.blog.application.queries.blog_post_queries import (
    GetBlogPostQuery,
    ListBlogPostsQuery,
)
from modules.blog.application.queries.blog_tag_queries import (
    GetBlogTagQuery,
    ListBlogTagsQuery,
)
from modules.blog.presentation.exception_handlers import (
    register_blog_exception_handlers,
)
from modules.blog.presentation.routers.admin_blog_category_router import (
    router as category_router,
)
from modules.blog.presentation.routers.admin_blog_post_router import (
    router as post_router,
)
from modules.blog.presentation.routers.admin_blog_tag_router import router as tag_router


class FakeCreateBlogCategoryUseCase:
    async def execute(self, command: CreateBlogCategoryCommand) -> BlogCategoryResult:
        raise NotImplementedError


class FakeGetBlogCategoryUseCase:
    async def execute(self, query: GetBlogCategoryQuery) -> BlogCategoryResult:
        raise NotImplementedError


class FakeListBlogCategoriesUseCase:
    async def execute(self, query: ListBlogCategoriesQuery):
        raise NotImplementedError


class FakeUpdateBlogCategoryUseCase:
    async def execute(self, command):
        raise NotImplementedError


class FakeDeleteBlogCategoryUseCase:
    async def execute(self, command) -> None:
        raise NotImplementedError


class FakeCreateBlogTagUseCase:
    async def execute(self, command: CreateBlogTagCommand) -> BlogTagResult:
        raise NotImplementedError


class FakeGetBlogTagUseCase:
    async def execute(self, query: GetBlogTagQuery) -> BlogTagResult:
        raise NotImplementedError


class FakeListBlogTagsUseCase:
    async def execute(self, query: ListBlogTagsQuery):
        raise NotImplementedError


class FakeUpdateBlogTagUseCase:
    async def execute(self, command):
        raise NotImplementedError


class FakeDeleteBlogTagUseCase:
    async def execute(self, command) -> None:
        raise NotImplementedError


class FakeCreateBlogPostUseCase:
    async def execute(self, command: CreateBlogPostCommand) -> BlogPostResult:
        raise NotImplementedError


class FakeGetBlogPostUseCase:
    async def execute(self, query: GetBlogPostQuery) -> BlogPostResult:
        raise NotImplementedError


class FakeListBlogPostsUseCase:
    async def execute(self, query: ListBlogPostsQuery):
        raise NotImplementedError


class FakeUpdateBlogPostUseCase:
    async def execute(self, command) -> BlogPostResult:
        raise NotImplementedError


class FakeDeleteBlogPostUseCase:
    async def execute(self, command) -> None:
        raise NotImplementedError


class FakePublishBlogPostUseCase:
    async def execute(self, command) -> BlogPostResult:
        raise NotImplementedError


class FakeArchiveBlogPostUseCase:
    async def execute(self, command) -> BlogPostResult:
        raise NotImplementedError


@pytest.fixture
def current_user() -> CurrentUser:
    return CurrentUser(
        id=uuid4(),
        email="editor@example.com",
        display_name="Editor User",
        role=UserRole.EDITOR,
        is_active=True,
    )


@pytest.fixture
def blog_app() -> FastAPI:
    app = FastAPI()
    register_auth_exception_handlers(app)
    register_blog_exception_handlers(app)
    app.include_router(category_router, prefix="/api/v1")
    app.include_router(tag_router, prefix="/api/v1")
    app.include_router(post_router, prefix="/api/v1")
    return app


@pytest.fixture
def blog_client(blog_app: FastAPI) -> TestClient:
    return TestClient(blog_app)


@pytest.fixture
def authenticated_blog_app(
    blog_app: FastAPI,
    current_user: CurrentUser,
) -> FastAPI:
    blog_app.dependency_overrides[get_current_user] = lambda: current_user
    return blog_app


@pytest.fixture
def authenticated_blog_client(
    authenticated_blog_app: FastAPI,
) -> TestClient:
    return TestClient(authenticated_blog_app)
