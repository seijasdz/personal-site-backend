from modules.certifications.application.dto.public_certification_results import (
    PublicCertificationListItemResult,
    PublicCertificationListResult,
    PublicCertificationTechnologyResult,
)
from modules.certifications.domain.read_models.public_certification_read_models import (
    PublicCertificationListFilters,
    PublicCertificationListItemReadModel,
)


class PublicCertificationApplicationMapper:
    @staticmethod
    def to_list_item_result(
        read_model: PublicCertificationListItemReadModel,
    ) -> PublicCertificationListItemResult:
        return PublicCertificationListItemResult(
            id=read_model.id,
            title=read_model.title,
            slug=read_model.slug,
            issuer=read_model.issuer,
            issued_at=read_model.issued_at,
            expires_at=read_model.expires_at,
            credential_id=read_model.credential_id,
            credential_url=read_model.credential_url,
            is_featured=read_model.is_featured,
            badge_media_id=read_model.badge_media_id,
            badge_key=read_model.badge_key,
            badge_image_url=read_model.badge_image_url,
            technologies=[
                PublicCertificationTechnologyResult(
                    technology_id=technology.technology_id,
                    display_order=technology.display_order,
                )
                for technology in read_model.technologies
            ],
            created_at=read_model.created_at,
            updated_at=read_model.updated_at,
        )

    @staticmethod
    def to_list_result(
        *,
        items: list[PublicCertificationListItemReadModel],
        page: int,
        page_size: int,
        total: int,
    ) -> PublicCertificationListResult:
        list_items = [
            PublicCertificationApplicationMapper.to_list_item_result(item)
            for item in items
        ]
        pages = (total + page_size - 1) // page_size if page_size > 0 else 0
        return PublicCertificationListResult(
            items=list_items,
            page=page,
            page_size=page_size,
            total=total,
            pages=pages,
        )

    @staticmethod
    def to_list_filters(*, featured: bool | None) -> PublicCertificationListFilters:
        return PublicCertificationListFilters(featured=featured)
