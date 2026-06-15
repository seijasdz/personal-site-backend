from uuid import UUID

from modules.blog.application.commands.blog_category_commands import (
    CreateBlogCategoryCommand,
    DeleteBlogCategoryCommand,
    UpdateBlogCategoryCommand,
)
from modules.blog.application.commands.blog_post_commands import (
    ArchiveBlogPostCommand,
    BlogPostRelatedPostCommand,
    BlogPostTagCommand,
    BlogPostTechnologyCommand,
    CreateBlogPostCommand,
    DeleteBlogPostCommand,
    PublishBlogPostCommand,
    UpdateBlogPostCommand,
)
from modules.blog.application.commands.blog_tag_commands import (
    CreateBlogTagCommand,
    DeleteBlogTagCommand,
    UpdateBlogTagCommand,
)
from modules.blog.application.dto.blog_category_results import (
    BlogCategoryListItemResult,
    BlogCategoryListResult,
    BlogCategoryResult,
)
from modules.blog.application.dto.blog_post_results import (
    BlogPostListItemResult,
    BlogPostListResult,
    BlogPostResult,
)
from modules.blog.application.dto.blog_tag_results import (
    BlogTagListItemResult,
    BlogTagListResult,
    BlogTagResult,
)
from modules.blog.presentation.requests.blog_category_requests import (
    CreateBlogCategoryRequest,
    UpdateBlogCategoryRequest,
)
from modules.blog.presentation.requests.blog_post_requests import (
    CreateBlogPostRequest,
    SeoMetaRequest,
    UpdateBlogPostRequest,
)
from modules.blog.presentation.requests.blog_tag_requests import (
    CreateBlogTagRequest,
    UpdateBlogTagRequest,
)
from modules.blog.presentation.responses.blog_category_responses import (
    BlogCategoryListItemResponse,
    BlogCategoryListResponse,
    BlogCategoryResponse,
)
from modules.blog.presentation.responses.blog_post_responses import (
    BlogPostListItemResponse,
    BlogPostListResponse,
    BlogPostRelatedPostResponse,
    BlogPostResponse,
    BlogPostTagResponse,
    BlogPostTechnologyResponse,
    SeoMetaResponse,
)
from modules.blog.presentation.responses.blog_tag_responses import (
    BlogTagListItemResponse,
    BlogTagListResponse,
    BlogTagResponse,
)
from shared.value_objects.seo_meta import SeoMeta


class BlogPresentationMapper:
    @staticmethod
    def to_create_category_command(
        request: CreateBlogCategoryRequest,
        *,
        actor_id: UUID,
    ) -> CreateBlogCategoryCommand:
        return CreateBlogCategoryCommand(
            name=request.name,
            actor_id=actor_id,
            slug=request.slug,
            description=request.description,
        )

    @staticmethod
    def to_update_category_command(
        category_id: UUID,
        request: UpdateBlogCategoryRequest,
        *,
        actor_id: UUID,
    ) -> UpdateBlogCategoryCommand:
        return UpdateBlogCategoryCommand(
            category_id=category_id,
            name=request.name,
            actor_id=actor_id,
            slug=request.slug,
            description=request.description,
        )

    @staticmethod
    def to_delete_category_command(
        category_id: UUID,
        *,
        actor_id: UUID,
    ) -> DeleteBlogCategoryCommand:
        return DeleteBlogCategoryCommand(category_id=category_id, actor_id=actor_id)

    @staticmethod
    def to_category_response(result: BlogCategoryResult) -> BlogCategoryResponse:
        return BlogCategoryResponse(
            category_id=result.category_id,
            name=result.name,
            slug=result.slug,
            description=result.description,
            created_by=result.created_by,
            updated_by=result.updated_by,
            created_at=result.created_at,
            updated_at=result.updated_at,
        )

    @staticmethod
    def to_category_list_response(
        result: BlogCategoryListResult,
    ) -> BlogCategoryListResponse:
        return BlogCategoryListResponse(
            items=[
                BlogPresentationMapper.to_category_list_item_response(item)
                for item in result.items
            ],
            page=result.page,
            page_size=result.page_size,
            total=result.total,
            pages=result.pages,
        )

    @staticmethod
    def to_category_list_item_response(
        item: BlogCategoryListItemResult,
    ) -> BlogCategoryListItemResponse:
        return BlogCategoryListItemResponse(
            category_id=item.category_id,
            name=item.name,
            slug=item.slug,
            created_at=item.created_at,
            updated_at=item.updated_at,
        )

    @staticmethod
    def to_create_tag_command(
        request: CreateBlogTagRequest,
        *,
        actor_id: UUID,
    ) -> CreateBlogTagCommand:
        return CreateBlogTagCommand(
            name=request.name,
            actor_id=actor_id,
            slug=request.slug,
        )

    @staticmethod
    def to_update_tag_command(
        tag_id: UUID,
        request: UpdateBlogTagRequest,
        *,
        actor_id: UUID,
    ) -> UpdateBlogTagCommand:
        return UpdateBlogTagCommand(
            tag_id=tag_id,
            name=request.name,
            actor_id=actor_id,
            slug=request.slug,
        )

    @staticmethod
    def to_delete_tag_command(tag_id: UUID, *, actor_id: UUID) -> DeleteBlogTagCommand:
        return DeleteBlogTagCommand(tag_id=tag_id, actor_id=actor_id)

    @staticmethod
    def to_tag_response(result: BlogTagResult) -> BlogTagResponse:
        return BlogTagResponse(
            tag_id=result.tag_id,
            name=result.name,
            slug=result.slug,
            created_by=result.created_by,
            updated_by=result.updated_by,
            created_at=result.created_at,
            updated_at=result.updated_at,
        )

    @staticmethod
    def to_tag_list_response(result: BlogTagListResult) -> BlogTagListResponse:
        return BlogTagListResponse(
            items=[
                BlogPresentationMapper.to_tag_list_item_response(item)
                for item in result.items
            ],
            page=result.page,
            page_size=result.page_size,
            total=result.total,
            pages=result.pages,
        )

    @staticmethod
    def to_tag_list_item_response(
        item: BlogTagListItemResult,
    ) -> BlogTagListItemResponse:
        return BlogTagListItemResponse(
            tag_id=item.tag_id,
            name=item.name,
            slug=item.slug,
            created_at=item.created_at,
            updated_at=item.updated_at,
        )

    @staticmethod
    def to_create_post_command(
        request: CreateBlogPostRequest,
        *,
        actor_id: UUID,
    ) -> CreateBlogPostCommand:
        return CreateBlogPostCommand(
            title=request.title,
            excerpt=request.excerpt,
            content=request.content,
            category_id=request.category_id,
            actor_id=actor_id,
            slug=request.slug,
            publish_at=request.publish_at,
            seo_meta=_to_seo_meta(request.seo_meta),
            cover_media_id=request.cover_media_id,
            tags=[
                BlogPostTagCommand(tag_id=tag.tag_id) for tag in request.tags
            ],
            technologies=[
                BlogPostTechnologyCommand(
                    technology_id=link.technology_id,
                    display_order=link.display_order,
                )
                for link in request.technologies
            ],
            related_posts=[
                BlogPostRelatedPostCommand(
                    related_post_id=link.related_post_id,
                    display_order=link.display_order,
                )
                for link in request.related_posts
            ],
        )

    @staticmethod
    def to_update_post_command(
        blog_post_id: UUID,
        request: UpdateBlogPostRequest,
        *,
        actor_id: UUID,
    ) -> UpdateBlogPostCommand:
        return UpdateBlogPostCommand(
            blog_post_id=blog_post_id,
            title=request.title,
            excerpt=request.excerpt,
            content=request.content,
            category_id=request.category_id,
            is_featured=request.is_featured,
            actor_id=actor_id,
            slug=request.slug,
            publish_at=request.publish_at,
            seo_meta=_to_seo_meta(request.seo_meta),
            cover_media_id=request.cover_media_id,
            tags=[
                BlogPostTagCommand(tag_id=tag.tag_id) for tag in request.tags
            ],
            technologies=[
                BlogPostTechnologyCommand(
                    technology_id=link.technology_id,
                    display_order=link.display_order,
                )
                for link in request.technologies
            ],
            related_posts=[
                BlogPostRelatedPostCommand(
                    related_post_id=link.related_post_id,
                    display_order=link.display_order,
                )
                for link in request.related_posts
            ],
        )

    @staticmethod
    def to_delete_post_command(
        blog_post_id: UUID,
        *,
        actor_id: UUID,
    ) -> DeleteBlogPostCommand:
        return DeleteBlogPostCommand(blog_post_id=blog_post_id, actor_id=actor_id)

    @staticmethod
    def to_publish_post_command(
        blog_post_id: UUID,
        *,
        actor_id: UUID,
    ) -> PublishBlogPostCommand:
        return PublishBlogPostCommand(blog_post_id=blog_post_id, actor_id=actor_id)

    @staticmethod
    def to_archive_post_command(
        blog_post_id: UUID,
        *,
        actor_id: UUID,
    ) -> ArchiveBlogPostCommand:
        return ArchiveBlogPostCommand(blog_post_id=blog_post_id, actor_id=actor_id)

    @staticmethod
    def to_post_response(result: BlogPostResult) -> BlogPostResponse:
        return BlogPostResponse(
            blog_post_id=result.blog_post_id,
            title=result.title,
            slug=result.slug,
            excerpt=result.excerpt,
            content=result.content,
            reading_time=result.reading_time,
            publication_status=result.publication_status,
            is_featured=result.is_featured,
            publish_at=result.publish_at,
            seo_meta=SeoMetaResponse(
                title=result.seo_meta.title,
                description=result.seo_meta.description,
                keywords=result.seo_meta.keywords,
                og_image=result.seo_meta.og_image,
            ),
            cover_media_id=result.cover_media_id,
            category_id=result.category_id,
            tags=[
                BlogPostTagResponse(tag_id=tag.tag_id) for tag in result.tags
            ],
            technologies=[
                BlogPostTechnologyResponse(
                    technology_id=link.technology_id,
                    display_order=link.display_order,
                )
                for link in result.technologies
            ],
            related_posts=[
                BlogPostRelatedPostResponse(
                    related_post_id=link.related_post_id,
                    display_order=link.display_order,
                )
                for link in result.related_posts
            ],
            created_by=result.created_by,
            updated_by=result.updated_by,
            created_at=result.created_at,
            updated_at=result.updated_at,
        )

    @staticmethod
    def to_post_list_response(result: BlogPostListResult) -> BlogPostListResponse:
        return BlogPostListResponse(
            items=[
                BlogPresentationMapper.to_post_list_item_response(item)
                for item in result.items
            ],
            page=result.page,
            page_size=result.page_size,
            total=result.total,
            pages=result.pages,
        )

    @staticmethod
    def to_post_list_item_response(
        item: BlogPostListItemResult,
    ) -> BlogPostListItemResponse:
        return BlogPostListItemResponse(
            blog_post_id=item.blog_post_id,
            title=item.title,
            slug=item.slug,
            excerpt=item.excerpt,
            reading_time=item.reading_time,
            publication_status=item.publication_status,
            is_featured=item.is_featured,
            category_id=item.category_id,
            created_at=item.created_at,
            updated_at=item.updated_at,
        )


def _to_seo_meta(request: SeoMetaRequest | None) -> SeoMeta:
    if request is None:
        return SeoMeta()
    return SeoMeta(
        title=request.title,
        description=request.description,
        keywords=request.keywords,
        og_image=request.og_image,
    )
