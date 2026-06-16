from modules.blog.application.dto.public_blog_post_results import (
    PublicBlogCategoryResult,
    PublicBlogPostListItemResult,
    PublicBlogPostListResult,
    PublicBlogPostResult,
    PublicBlogPostTechnologyResult,
    PublicBlogTagResult,
)
from modules.blog.domain.read_models.public_blog_post_read_models import (
    PublicBlogPostDetailReadModel,
    PublicBlogPostListFilters,
    PublicBlogPostListItemReadModel,
)


class PublicBlogPostApplicationMapper:
    @staticmethod
    def _to_category_result(category) -> PublicBlogCategoryResult:
        return PublicBlogCategoryResult(
            id=category.id,
            name=category.name,
            slug=category.slug,
        )

    @staticmethod
    def to_detail_result(
        read_model: PublicBlogPostDetailReadModel,
    ) -> PublicBlogPostResult:
        return PublicBlogPostResult(
            id=read_model.id,
            title=read_model.title,
            slug=read_model.slug,
            excerpt=read_model.excerpt,
            content=read_model.content,
            reading_time=read_model.reading_time,
            is_featured=read_model.is_featured,
            publish_at=read_model.publish_at,
            seo_meta=read_model.seo_meta,
            cover_media_id=read_model.cover_media_id,
            category=PublicBlogPostApplicationMapper._to_category_result(
                read_model.category
            ),
            tags=[
                PublicBlogTagResult(id=tag.id, name=tag.name, slug=tag.slug)
                for tag in read_model.tags
            ],
            technologies=[
                PublicBlogPostTechnologyResult(
                    technology_id=technology.technology_id,
                    display_order=technology.display_order,
                )
                for technology in read_model.technologies
            ],
            created_at=read_model.created_at,
            updated_at=read_model.updated_at,
        )

    @staticmethod
    def to_list_item_result(
        read_model: PublicBlogPostListItemReadModel,
    ) -> PublicBlogPostListItemResult:
        return PublicBlogPostListItemResult(
            id=read_model.id,
            title=read_model.title,
            slug=read_model.slug,
            excerpt=read_model.excerpt,
            reading_time=read_model.reading_time,
            is_featured=read_model.is_featured,
            cover_media_id=read_model.cover_media_id,
            category=PublicBlogPostApplicationMapper._to_category_result(
                read_model.category
            ),
            created_at=read_model.created_at,
            updated_at=read_model.updated_at,
        )

    @staticmethod
    def to_list_result(
        *,
        items: list[PublicBlogPostListItemReadModel],
        page: int,
        page_size: int,
        total: int,
    ) -> PublicBlogPostListResult:
        list_items = [
            PublicBlogPostApplicationMapper.to_list_item_result(item)
            for item in items
        ]
        pages = (total + page_size - 1) // page_size if page_size > 0 else 0
        return PublicBlogPostListResult(
            items=list_items,
            page=page,
            page_size=page_size,
            total=total,
            pages=pages,
        )

    @staticmethod
    def to_list_filters(
        *,
        featured: bool | None,
        category: str | None,
        tag: str | None,
    ) -> PublicBlogPostListFilters:
        return PublicBlogPostListFilters(
            featured=featured,
            category_slug=category,
            tag_slug=tag,
        )
