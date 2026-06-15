from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class GetBlogCategoryQuery:
    category_id: UUID


@dataclass(frozen=True)
class ListBlogCategoriesQuery:
    page: int = 1
    page_size: int = 20
