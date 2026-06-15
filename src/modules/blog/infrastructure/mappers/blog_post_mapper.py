from modules.blog.domain.entities.blog_post import BlogPost
from modules.blog.domain.value_objects.blog_post_related_post_link import (
    BlogPostRelatedPostLink,
)
from modules.blog.domain.value_objects.blog_post_tag_link import BlogPostTagLink
from modules.blog.domain.value_objects.blog_post_technology_link import (
    BlogPostTechnologyLink,
)
from modules.blog.infrastructure.database.blog_join_models import (
    BlogPostRelatedPostModel,
    BlogPostTagModel,
    BlogPostTechnologyModel,
)
from modules.blog.infrastructure.database.blog_post_model import BlogPostModel
from shared.value_objects.seo_meta import SeoMeta


class BlogPostMapper:
    @staticmethod
    def to_domain(
        model: BlogPostModel,
        *,
        tag_models: list[BlogPostTagModel],
        technology_models: list[BlogPostTechnologyModel],
        related_post_models: list[BlogPostRelatedPostModel],
    ) -> BlogPost:
        technologies = sorted(technology_models, key=lambda item: item.display_order)
        related_posts = sorted(
            related_post_models,
            key=lambda item: item.display_order,
        )
        seo_meta_data = model.seo_meta or {}
        return BlogPost(
            id=model.id,
            title=model.title,
            slug=model.slug,
            excerpt=model.excerpt,
            content=model.content,
            reading_time=model.reading_time,
            publication_status=model.publication_status,
            is_featured=model.is_featured,
            publish_at=model.publish_at,
            seo_meta=SeoMeta(
                title=seo_meta_data.get("title", ""),
                description=seo_meta_data.get("description", ""),
                keywords=seo_meta_data.get("keywords", ""),
                og_image=seo_meta_data.get("og_image", ""),
            ),
            cover_media_id=model.cover_media_id,
            category_id=model.category_id,
            tags=[
                BlogPostTagLink(tag_id=link.tag_id)
                for link in tag_models
            ],
            technologies=[
                BlogPostTechnologyLink(
                    technology_id=link.technology_id,
                    display_order=link.display_order,
                )
                for link in technologies
            ],
            related_posts=[
                BlogPostRelatedPostLink(
                    related_post_id=link.related_post_id,
                    display_order=link.display_order,
                )
                for link in related_posts
            ],
            created_by=model.created_by,
            updated_by=model.updated_by,
            created_at=model.created_at,
            updated_at=model.updated_at,
            deleted_at=model.deleted_at,
        )

    @staticmethod
    def to_model(entity: BlogPost) -> BlogPostModel:
        model = BlogPostModel(
            id=entity.id,
            title=entity.title,
            slug=entity.slug,
            excerpt=entity.excerpt,
            content=entity.content,
            reading_time=entity.reading_time,
            publication_status=entity.publication_status,
            is_featured=entity.is_featured,
            publish_at=entity.publish_at,
            seo_meta=_seo_meta_to_dict(entity.seo_meta),
            cover_media_id=entity.cover_media_id,
            category_id=entity.category_id,
            created_by=entity.created_by,
            updated_by=entity.updated_by,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            deleted_at=entity.deleted_at,
        )
        BlogPostMapper.apply_search_vector(model)
        return model

    @staticmethod
    def update_model(model: BlogPostModel, entity: BlogPost) -> None:
        model.title = entity.title
        model.slug = entity.slug
        model.excerpt = entity.excerpt
        model.content = entity.content
        model.reading_time = entity.reading_time
        model.publication_status = entity.publication_status
        model.is_featured = entity.is_featured
        model.publish_at = entity.publish_at
        model.seo_meta = _seo_meta_to_dict(entity.seo_meta)
        model.cover_media_id = entity.cover_media_id
        model.category_id = entity.category_id
        model.updated_by = entity.updated_by
        model.updated_at = entity.updated_at
        model.deleted_at = entity.deleted_at
        BlogPostMapper.apply_search_vector(model)

    @staticmethod
    def apply_search_vector(model: BlogPostModel) -> None:
        from sqlalchemy import func

        search_text = " ".join(
            part for part in (model.title, model.excerpt, model.content) if part
        )
        model.search_vector = func.to_tsvector("english", search_text)

    @staticmethod
    def to_tag_models(entity: BlogPost) -> list[BlogPostTagModel]:
        return [
            BlogPostTagModel(
                blog_post_id=entity.id,
                tag_id=link.tag_id,
            )
            for link in entity.tags
        ]

    @staticmethod
    def to_technology_models(entity: BlogPost) -> list[BlogPostTechnologyModel]:
        return [
            BlogPostTechnologyModel(
                blog_post_id=entity.id,
                technology_id=link.technology_id,
                display_order=link.display_order,
            )
            for link in entity.technologies
        ]

    @staticmethod
    def to_related_post_models(entity: BlogPost) -> list[BlogPostRelatedPostModel]:
        return [
            BlogPostRelatedPostModel(
                blog_post_id=entity.id,
                related_post_id=link.related_post_id,
                display_order=link.display_order,
            )
            for link in entity.related_posts
        ]


def _seo_meta_to_dict(seo_meta: SeoMeta) -> dict[str, str]:
    return {
        "title": seo_meta.title,
        "description": seo_meta.description,
        "keywords": seo_meta.keywords,
        "og_image": seo_meta.og_image,
    }
