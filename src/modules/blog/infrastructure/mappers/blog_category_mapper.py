from modules.blog.domain.entities.blog_category import BlogCategory
from modules.blog.infrastructure.database.blog_category_model import BlogCategoryModel


class BlogCategoryMapper:
    @staticmethod
    def to_domain(model: BlogCategoryModel) -> BlogCategory:
        return BlogCategory(
            id=model.id,
            name=model.name,
            slug=model.slug,
            description=model.description,
            created_by=model.created_by,
            updated_by=model.updated_by,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    @staticmethod
    def to_model(entity: BlogCategory) -> BlogCategoryModel:
        return BlogCategoryModel(
            id=entity.id,
            name=entity.name,
            slug=entity.slug,
            description=entity.description,
            created_by=entity.created_by,
            updated_by=entity.updated_by,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )

    @staticmethod
    def update_model(model: BlogCategoryModel, entity: BlogCategory) -> None:
        model.name = entity.name
        model.slug = entity.slug
        model.description = entity.description
        model.updated_by = entity.updated_by
        model.updated_at = entity.updated_at
