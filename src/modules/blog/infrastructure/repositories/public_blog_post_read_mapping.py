from modules.blog.domain.read_models.public_blog_post_read_models import (
    PublicBlogCategoryReadModel,
    PublicBlogPostDetailReadModel,
    PublicBlogPostListItemReadModel,
    PublicBlogPostTechnologyReadModel,
    PublicBlogTagReadModel,
)
from modules.blog.infrastructure.database.blog_category_model import BlogCategoryModel
from modules.blog.infrastructure.database.blog_join_models import (
    BlogPostTagModel,
    BlogPostTechnologyModel,
)
from modules.blog.infrastructure.database.blog_post_model import BlogPostModel
from modules.blog.infrastructure.database.blog_tag_model import BlogTagModel
from shared.value_objects.seo_meta import SeoMeta


def map_category_model(model: BlogCategoryModel) -> PublicBlogCategoryReadModel:
    return PublicBlogCategoryReadModel(
        id=model.id,
        name=model.name,
        slug=model.slug,
    )


def map_list_item_model(
    model: BlogPostModel,
    *,
    category: BlogCategoryModel,
) -> PublicBlogPostListItemReadModel:
    return PublicBlogPostListItemReadModel(
        id=model.id,
        title=model.title,
        slug=model.slug,
        excerpt=model.excerpt,
        reading_time=model.reading_time,
        is_featured=model.is_featured,
        cover_media_id=model.cover_media_id,
        category=map_category_model(category),
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def map_detail_model(
    model: BlogPostModel,
    *,
    category: BlogCategoryModel,
    tag_models: list[BlogTagModel],
    technology_models: list[BlogPostTechnologyModel],
) -> PublicBlogPostDetailReadModel:
    seo_meta_data = model.seo_meta or {}
    return PublicBlogPostDetailReadModel(
        id=model.id,
        title=model.title,
        slug=model.slug,
        excerpt=model.excerpt,
        content=model.content,
        reading_time=model.reading_time,
        is_featured=model.is_featured,
        publish_at=model.publish_at,
        seo_meta=SeoMeta(
            title=seo_meta_data.get("title", ""),
            description=seo_meta_data.get("description", ""),
            keywords=seo_meta_data.get("keywords", ""),
            og_image=seo_meta_data.get("og_image", ""),
        ),
        cover_media_id=model.cover_media_id,
        category=map_category_model(category),
        tags=[
            PublicBlogTagReadModel(id=tag.id, name=tag.name, slug=tag.slug)
            for tag in tag_models
        ],
        technologies=[
            PublicBlogPostTechnologyReadModel(
                technology_id=technology.technology_id,
                display_order=technology.display_order,
            )
            for technology in technology_models
        ],
        created_at=model.created_at,
        updated_at=model.updated_at,
    )
