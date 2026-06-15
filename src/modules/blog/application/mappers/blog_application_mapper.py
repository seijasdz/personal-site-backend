from modules.blog.application.commands.blog_post_commands import (
    BlogPostRelatedPostCommand,
    BlogPostTagCommand,
    BlogPostTechnologyCommand,
)
from modules.blog.application.dto.blog_category_results import (
    BlogCategoryListItemResult,
    BlogCategoryListResult,
    BlogCategoryResult,
)
from modules.blog.application.dto.blog_post_results import (
    BlogPostListItemResult,
    BlogPostListResult,
    BlogPostRelatedPostResult,
    BlogPostResult,
    BlogPostTagResult,
    BlogPostTechnologyResult,
)
from modules.blog.application.dto.blog_tag_results import (
    BlogTagListItemResult,
    BlogTagListResult,
    BlogTagResult,
)
from modules.blog.domain.entities.blog_category import BlogCategory
from modules.blog.domain.entities.blog_post import BlogPost
from modules.blog.domain.entities.blog_tag import BlogTag
from modules.blog.domain.value_objects.blog_post_related_post_link import (
    BlogPostRelatedPostLink,
)
from modules.blog.domain.value_objects.blog_post_tag_link import BlogPostTagLink
from modules.blog.domain.value_objects.blog_post_technology_link import (
    BlogPostTechnologyLink,
)
from shared.value_objects.seo_meta import SeoMeta


class BlogApplicationMapper:
    @staticmethod
    def to_blog_category_result(category: BlogCategory) -> BlogCategoryResult:
        return BlogCategoryResult(
            category_id=category.id,
            name=category.name,
            slug=category.slug,
            description=category.description,
            created_by=category.created_by,
            updated_by=category.updated_by,
            created_at=category.created_at,
            updated_at=category.updated_at,
        )

    @staticmethod
    def to_category_list_item_result(
        category: BlogCategory,
    ) -> BlogCategoryListItemResult:
        return BlogCategoryListItemResult(
            category_id=category.id,
            name=category.name,
            slug=category.slug,
            created_at=category.created_at,
            updated_at=category.updated_at,
        )

    @staticmethod
    def to_category_list_result(
        *,
        items: list[BlogCategory],
        page: int,
        page_size: int,
        total: int,
    ) -> BlogCategoryListResult:
        pages = (total + page_size - 1) // page_size if total else 0
        return BlogCategoryListResult(
            items=[
                BlogApplicationMapper.to_category_list_item_result(item)
                for item in items
            ],
            page=page,
            page_size=page_size,
            total=total,
            pages=pages,
        )

    @staticmethod
    def to_blog_tag_result(tag: BlogTag) -> BlogTagResult:
        return BlogTagResult(
            tag_id=tag.id,
            name=tag.name,
            slug=tag.slug,
            created_by=tag.created_by,
            updated_by=tag.updated_by,
            created_at=tag.created_at,
            updated_at=tag.updated_at,
        )

    @staticmethod
    def to_tag_list_item_result(tag: BlogTag) -> BlogTagListItemResult:
        return BlogTagListItemResult(
            tag_id=tag.id,
            name=tag.name,
            slug=tag.slug,
            created_at=tag.created_at,
            updated_at=tag.updated_at,
        )

    @staticmethod
    def to_tag_list_result(
        *,
        items: list[BlogTag],
        page: int,
        page_size: int,
        total: int,
    ) -> BlogTagListResult:
        pages = (total + page_size - 1) // page_size if total else 0
        return BlogTagListResult(
            items=[
                BlogApplicationMapper.to_tag_list_item_result(item) for item in items
            ],
            page=page,
            page_size=page_size,
            total=total,
            pages=pages,
        )

    @staticmethod
    def to_blog_post_result(blog_post: BlogPost) -> BlogPostResult:
        return BlogPostResult(
            blog_post_id=blog_post.id,
            title=blog_post.title,
            slug=blog_post.slug,
            excerpt=blog_post.excerpt,
            content=blog_post.content,
            reading_time=blog_post.reading_time,
            publication_status=blog_post.publication_status,
            is_featured=blog_post.is_featured,
            publish_at=blog_post.publish_at,
            seo_meta=blog_post.seo_meta,
            cover_media_id=blog_post.cover_media_id,
            category_id=blog_post.category_id,
            tags=[
                BlogPostTagResult(tag_id=link.tag_id) for link in blog_post.tags
            ],
            technologies=[
                BlogPostTechnologyResult(
                    technology_id=link.technology_id,
                    display_order=link.display_order,
                )
                for link in blog_post.technologies
            ],
            related_posts=[
                BlogPostRelatedPostResult(
                    related_post_id=link.related_post_id,
                    display_order=link.display_order,
                )
                for link in blog_post.related_posts
            ],
            created_by=blog_post.created_by,
            updated_by=blog_post.updated_by,
            created_at=blog_post.created_at,
            updated_at=blog_post.updated_at,
        )

    @staticmethod
    def to_post_list_item_result(blog_post: BlogPost) -> BlogPostListItemResult:
        return BlogPostListItemResult(
            blog_post_id=blog_post.id,
            title=blog_post.title,
            slug=blog_post.slug,
            excerpt=blog_post.excerpt,
            reading_time=blog_post.reading_time,
            publication_status=blog_post.publication_status,
            is_featured=blog_post.is_featured,
            category_id=blog_post.category_id,
            created_at=blog_post.created_at,
            updated_at=blog_post.updated_at,
        )

    @staticmethod
    def to_post_list_result(
        *,
        items: list[BlogPost],
        page: int,
        page_size: int,
        total: int,
    ) -> BlogPostListResult:
        pages = (total + page_size - 1) // page_size if total else 0
        return BlogPostListResult(
            items=[
                BlogApplicationMapper.to_post_list_item_result(item) for item in items
            ],
            page=page,
            page_size=page_size,
            total=total,
            pages=pages,
        )

    @staticmethod
    def to_tag_links(
        tags: list[BlogPostTagCommand] | None,
    ) -> list[BlogPostTagLink]:
        return [BlogPostTagLink(tag_id=link.tag_id) for link in tags or []]

    @staticmethod
    def to_technology_links(
        technologies: list[BlogPostTechnologyCommand] | None,
    ) -> list[BlogPostTechnologyLink]:
        return [
            BlogPostTechnologyLink(
                technology_id=link.technology_id,
                display_order=link.display_order,
            )
            for link in technologies or []
        ]

    @staticmethod
    def to_related_post_links(
        related_posts: list[BlogPostRelatedPostCommand] | None,
    ) -> list[BlogPostRelatedPostLink]:
        return [
            BlogPostRelatedPostLink(
                related_post_id=link.related_post_id,
                display_order=link.display_order,
            )
            for link in related_posts or []
        ]

    @staticmethod
    def resolve_seo_meta(seo_meta: SeoMeta | None) -> SeoMeta:
        return seo_meta or SeoMeta()
