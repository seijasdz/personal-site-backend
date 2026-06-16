from modules.blog.application.dto.public_blog_post_results import (
    PublicBlogPostListResult,
    PublicBlogPostResult,
)
from modules.blog.presentation.public.responses.public_blog_post_responses import (
    PublicBlogCategoryResponse,
    PublicBlogPostListItemResponse,
    PublicBlogPostListResponse,
    PublicBlogPostResponse,
    PublicBlogPostTechnologyResponse,
    PublicBlogTagResponse,
    SeoMetaResponse,
)
from modules.search.application.dto.discovery_results import RelatedContentListResult
from modules.search.presentation.public.responses.public_related_content_responses import (
    PublicRelatedContentListResponse,
    PublicRelatedContentResponse,
)


class PublicBlogPostPresentationMapper:
    @staticmethod
    def _to_category_response(category) -> PublicBlogCategoryResponse:
        return PublicBlogCategoryResponse(
            id=category.id,
            name=category.name,
            slug=category.slug,
        )

    @staticmethod
    def to_post_response(result: PublicBlogPostResult) -> PublicBlogPostResponse:
        return PublicBlogPostResponse(
            id=result.id,
            title=result.title,
            slug=result.slug,
            excerpt=result.excerpt,
            content=result.content,
            reading_time=result.reading_time,
            is_featured=result.is_featured,
            publish_at=result.publish_at,
            seo_meta=SeoMetaResponse(
                title=result.seo_meta.title,
                description=result.seo_meta.description,
                keywords=result.seo_meta.keywords,
                og_image=result.seo_meta.og_image,
            ),
            cover_media_id=result.cover_media_id,
            category=PublicBlogPostPresentationMapper._to_category_response(
                result.category
            ),
            tags=[
                PublicBlogTagResponse(id=tag.id, name=tag.name, slug=tag.slug)
                for tag in result.tags
            ],
            technologies=[
                PublicBlogPostTechnologyResponse(
                    technology_id=technology.technology_id,
                    display_order=technology.display_order,
                )
                for technology in result.technologies
            ],
            created_at=result.created_at,
            updated_at=result.updated_at,
        )

    @staticmethod
    def to_list_response(
        result: PublicBlogPostListResult,
    ) -> PublicBlogPostListResponse:
        return PublicBlogPostListResponse(
            items=[
                PublicBlogPostListItemResponse(
                    id=item.id,
                    title=item.title,
                    slug=item.slug,
                    excerpt=item.excerpt,
                    reading_time=item.reading_time,
                    is_featured=item.is_featured,
                    cover_media_id=item.cover_media_id,
                    category=PublicBlogPostPresentationMapper._to_category_response(
                        item.category
                    ),
                    created_at=item.created_at,
                    updated_at=item.updated_at,
                )
                for item in result.items
            ],
            page=result.page,
            page_size=result.page_size,
            total=result.total,
            pages=result.pages,
        )

    @staticmethod
    def to_related_content_response(
        result: RelatedContentListResult,
    ) -> PublicRelatedContentListResponse:
        return PublicRelatedContentListResponse(
            items=[
                PublicRelatedContentResponse(
                    id=item.id,
                    content_type=item.content_type,
                    title=item.title,
                    slug=item.slug,
                    score=item.score,
                    cover_media_id=item.cover_media_id,
                )
                for item in result.items
            ]
        )
