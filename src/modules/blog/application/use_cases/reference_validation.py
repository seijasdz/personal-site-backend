from uuid import UUID

from modules.blog.application.commands.blog_post_commands import (
    BlogPostRelatedPostCommand,
    BlogPostTagCommand,
    BlogPostTechnologyCommand,
)
from modules.blog.application.exceptions.blog_application_errors import (
    CategoryReferenceNotFoundError,
    MediaReferenceNotFoundError,
    RelatedBlogPostReferenceNotFoundError,
    TagReferenceNotFoundError,
    TechnologyReferenceNotFoundError,
)
from modules.blog.domain.repositories.blog_category_repository import (
    BlogCategoryRepository,
)
from modules.blog.domain.repositories.blog_post_repository import BlogPostRepository
from modules.blog.domain.repositories.blog_tag_repository import BlogTagRepository
from modules.media.application.contracts.media_asset_existence_port import (
    MediaAssetExistencePort,
)
from modules.technologies.application.contracts.technology_existence_port import (
    TechnologyExistencePort,
)


async def validate_blog_post_references(
    *,
    blog_post_id: UUID,
    category_id: UUID,
    cover_media_id: UUID | None,
    tags: list[BlogPostTagCommand] | None,
    technologies: list[BlogPostTechnologyCommand] | None,
    related_posts: list[BlogPostRelatedPostCommand] | None,
    blog_category_repository: BlogCategoryRepository,
    blog_tag_repository: BlogTagRepository,
    blog_post_repository: BlogPostRepository,
    media_asset_existence_port: MediaAssetExistencePort,
    technology_existence_port: TechnologyExistencePort,
) -> None:
    category = await blog_category_repository.get_by_id(category_id)
    if category is None:
        raise CategoryReferenceNotFoundError(
            f"Referenced blog category was not found: {category_id!r}."
        )

    if cover_media_id is not None:
        if not await media_asset_existence_port.exists(cover_media_id):
            raise MediaReferenceNotFoundError("Referenced media asset was not found.")

    for link in tags or []:
        tag = await blog_tag_repository.get_by_id(link.tag_id)
        if tag is None:
            raise TagReferenceNotFoundError(
                f"Referenced blog tag was not found: {link.tag_id!r}."
            )

    for link in technologies or []:
        if not await technology_existence_port.exists(link.technology_id):
            raise TechnologyReferenceNotFoundError(
                f"Referenced technology was not found: {link.technology_id!r}."
            )

    for link in related_posts or []:
        if link.related_post_id == blog_post_id:
            raise RelatedBlogPostReferenceNotFoundError(
                "A blog post cannot reference itself as related."
            )
        if not await blog_post_repository.exists(link.related_post_id):
            raise RelatedBlogPostReferenceNotFoundError(
                "Referenced related blog post was not found: "
                f"{link.related_post_id!r}."
            )
