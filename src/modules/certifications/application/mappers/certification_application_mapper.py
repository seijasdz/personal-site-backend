from modules.certifications.application.commands.certification_commands import (
    CertificationTechnologyCommand,
)
from modules.certifications.application.dto.certification_results import (
    CertificationListItemResult,
    CertificationListResult,
    CertificationResult,
    CertificationTechnologyResult,
)
from modules.certifications.domain.entities.certification import Certification
from modules.certifications.domain.value_objects.certification_technology_link import (
    CertificationTechnologyLink,
)


class CertificationApplicationMapper:
    @staticmethod
    def to_technology_links(
        commands: list[CertificationTechnologyCommand] | None,
    ) -> list[CertificationTechnologyLink]:
        return [
            CertificationTechnologyLink(
                technology_id=command.technology_id,
                display_order=command.display_order,
            )
            for command in commands or []
        ]

    @staticmethod
    def to_certification_result(certification: Certification) -> CertificationResult:
        return CertificationResult(
            certification_id=certification.id,
            title=certification.title,
            slug=certification.slug,
            issuer=certification.issuer,
            issued_at=certification.issued_at,
            expires_at=certification.expires_at,
            credential_id=certification.credential_id,
            credential_url=certification.credential_url,
            is_featured=certification.is_featured,
            badge_media_id=certification.badge_media_id,
            badge_key=certification.badge_key,
            badge_image_url=certification.badge_image_url,
            technologies=[
                CertificationTechnologyResult(
                    technology_id=link.technology_id,
                    display_order=link.display_order,
                )
                for link in certification.technologies
            ],
            created_by=certification.created_by,
            updated_by=certification.updated_by,
            created_at=certification.created_at,
            updated_at=certification.updated_at,
        )

    @staticmethod
    def to_list_item_result(
        certification: Certification,
    ) -> CertificationListItemResult:
        return CertificationListItemResult(
            certification_id=certification.id,
            title=certification.title,
            slug=certification.slug,
            issuer=certification.issuer,
            issued_at=certification.issued_at,
            expires_at=certification.expires_at,
            is_featured=certification.is_featured,
            badge_key=certification.badge_key,
            badge_image_url=certification.badge_image_url,
            created_at=certification.created_at,
            updated_at=certification.updated_at,
        )

    @staticmethod
    def to_list_result(
        *,
        items: list[Certification],
        page: int,
        page_size: int,
        total: int,
        pages: int,
    ) -> CertificationListResult:
        return CertificationListResult(
            items=[
                CertificationApplicationMapper.to_list_item_result(item)
                for item in items
            ],
            page=page,
            page_size=page_size,
            total=total,
            pages=pages,
        )
