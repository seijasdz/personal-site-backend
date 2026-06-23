from modules.certifications.application.dto.public_certification_results import (
    PublicCertificationListResult,
)
from modules.certifications.presentation.public.responses.public_certification_responses import (  # noqa: E501
    PublicCertificationListItemResponse,
    PublicCertificationListResponse,
    PublicCertificationTechnologyResponse,
)


class PublicCertificationPresentationMapper:
    @staticmethod
    def to_list_response(
        result: PublicCertificationListResult,
    ) -> PublicCertificationListResponse:
        return PublicCertificationListResponse(
            items=[
                PublicCertificationListItemResponse(
                    id=item.id,
                    title=item.title,
                    slug=item.slug,
                    issuer=item.issuer,
                    issued_at=item.issued_at,
                    expires_at=item.expires_at,
                    credential_id=item.credential_id,
                    credential_url=item.credential_url,
                    is_featured=item.is_featured,
                    badge_media_id=item.badge_media_id,
                    badge_key=item.badge_key,
                    badge_image_url=item.badge_image_url,
                    technologies=[
                        PublicCertificationTechnologyResponse(
                            technology_id=technology.technology_id,
                            display_order=technology.display_order,
                        )
                        for technology in item.technologies
                    ],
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
