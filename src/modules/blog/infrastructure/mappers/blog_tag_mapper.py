from modules.blog.domain.entities.blog_tag import BlogTag
from modules.blog.infrastructure.database.blog_tag_model import BlogTagModel


class BlogTagMapper:
    @staticmethod
    def to_domain(model: BlogTagModel) -> BlogTag:
        return BlogTag(
            id=model.id,
            name=model.name,
            slug=model.slug,
            created_by=model.created_by,
            updated_by=model.updated_by,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    @staticmethod
    def to_model(entity: BlogTag) -> BlogTagModel:
        return BlogTagModel(
            id=entity.id,
            name=entity.name,
            slug=entity.slug,
            created_by=entity.created_by,
            updated_by=entity.updated_by,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )

    @staticmethod
    def update_model(model: BlogTagModel, entity: BlogTag) -> None:
        model.name = entity.name
        model.slug = entity.slug
        model.updated_by = entity.updated_by
        model.updated_at = entity.updated_at
