from shared.domain.contracts.slug_service import SlugService
from shared.domain.services.default_slug_service import DefaultSlugService
from shared.value_objects.slug import Slug


def resolve_architecture_entry_slug(
    *,
    title: str,
    slug: str | None,
    slug_service: SlugService | None = None,
) -> Slug:
    service = slug_service or DefaultSlugService()
    if slug is not None and slug.strip():
        return service.normalize(slug)
    return service.generate_from_text(title)
