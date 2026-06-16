from infra.bootstrap.blog import (
    build_get_public_blog_post_by_slug_use_case,
    build_get_public_related_blog_posts_use_case,
    build_list_public_blog_posts_use_case,
)
from modules.blog.application.use_cases.get_public_related_blog_posts_use_case import (
    GetPublicRelatedBlogPostsUseCase,
)
from modules.blog.application.use_cases.public_blog_post_use_cases import (
    GetPublicBlogPostBySlugUseCase,
    ListPublicBlogPostsUseCase,
)


def get_list_public_blog_posts_use_case() -> ListPublicBlogPostsUseCase:
    return build_list_public_blog_posts_use_case()


def get_get_public_blog_post_by_slug_use_case() -> GetPublicBlogPostBySlugUseCase:
    return build_get_public_blog_post_by_slug_use_case()


def get_get_public_related_blog_posts_use_case() -> GetPublicRelatedBlogPostsUseCase:
    return build_get_public_related_blog_posts_use_case()
