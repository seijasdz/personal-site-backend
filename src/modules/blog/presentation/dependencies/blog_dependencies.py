from infra.bootstrap.blog import (
    build_archive_blog_post_use_case,
    build_create_blog_category_use_case,
    build_create_blog_post_use_case,
    build_create_blog_tag_use_case,
    build_delete_blog_category_use_case,
    build_delete_blog_post_use_case,
    build_delete_blog_tag_use_case,
    build_get_blog_category_use_case,
    build_get_blog_post_use_case,
    build_get_blog_tag_use_case,
    build_list_blog_categories_use_case,
    build_list_blog_posts_use_case,
    build_list_blog_tags_use_case,
    build_publish_blog_post_use_case,
    build_update_blog_category_use_case,
    build_update_blog_post_use_case,
    build_update_blog_tag_use_case,
)
from modules.blog.application.use_cases.archive_blog_post_use_case import (
    ArchiveBlogPostUseCase,
)
from modules.blog.application.use_cases.blog_category_query_use_cases import (
    GetBlogCategoryUseCase,
    ListBlogCategoriesUseCase,
)
from modules.blog.application.use_cases.blog_post_query_use_cases import (
    GetBlogPostUseCase,
    ListBlogPostsUseCase,
)
from modules.blog.application.use_cases.blog_tag_query_use_cases import (
    GetBlogTagUseCase,
    ListBlogTagsUseCase,
)
from modules.blog.application.use_cases.create_blog_category_use_case import (
    CreateBlogCategoryUseCase,
)
from modules.blog.application.use_cases.create_blog_post_use_case import (
    CreateBlogPostUseCase,
)
from modules.blog.application.use_cases.create_blog_tag_use_case import (
    CreateBlogTagUseCase,
)
from modules.blog.application.use_cases.delete_blog_category_use_case import (
    DeleteBlogCategoryUseCase,
)
from modules.blog.application.use_cases.delete_blog_post_use_case import (
    DeleteBlogPostUseCase,
)
from modules.blog.application.use_cases.delete_blog_tag_use_case import (
    DeleteBlogTagUseCase,
)
from modules.blog.application.use_cases.publish_blog_post_use_case import (
    PublishBlogPostUseCase,
)
from modules.blog.application.use_cases.update_blog_category_use_case import (
    UpdateBlogCategoryUseCase,
)
from modules.blog.application.use_cases.update_blog_post_use_case import (
    UpdateBlogPostUseCase,
)
from modules.blog.application.use_cases.update_blog_tag_use_case import (
    UpdateBlogTagUseCase,
)


def get_create_blog_category_use_case() -> CreateBlogCategoryUseCase:
    return build_create_blog_category_use_case()


def get_update_blog_category_use_case() -> UpdateBlogCategoryUseCase:
    return build_update_blog_category_use_case()


def get_delete_blog_category_use_case() -> DeleteBlogCategoryUseCase:
    return build_delete_blog_category_use_case()


def get_get_blog_category_use_case() -> GetBlogCategoryUseCase:
    return build_get_blog_category_use_case()


def get_list_blog_categories_use_case() -> ListBlogCategoriesUseCase:
    return build_list_blog_categories_use_case()


def get_create_blog_tag_use_case() -> CreateBlogTagUseCase:
    return build_create_blog_tag_use_case()


def get_update_blog_tag_use_case() -> UpdateBlogTagUseCase:
    return build_update_blog_tag_use_case()


def get_delete_blog_tag_use_case() -> DeleteBlogTagUseCase:
    return build_delete_blog_tag_use_case()


def get_get_blog_tag_use_case() -> GetBlogTagUseCase:
    return build_get_blog_tag_use_case()


def get_list_blog_tags_use_case() -> ListBlogTagsUseCase:
    return build_list_blog_tags_use_case()


def get_create_blog_post_use_case() -> CreateBlogPostUseCase:
    return build_create_blog_post_use_case()


def get_update_blog_post_use_case() -> UpdateBlogPostUseCase:
    return build_update_blog_post_use_case()


def get_delete_blog_post_use_case() -> DeleteBlogPostUseCase:
    return build_delete_blog_post_use_case()


def get_publish_blog_post_use_case() -> PublishBlogPostUseCase:
    return build_publish_blog_post_use_case()


def get_archive_blog_post_use_case() -> ArchiveBlogPostUseCase:
    return build_archive_blog_post_use_case()


def get_get_blog_post_use_case() -> GetBlogPostUseCase:
    return build_get_blog_post_use_case()


def get_list_blog_posts_use_case() -> ListBlogPostsUseCase:
    return build_list_blog_posts_use_case()
