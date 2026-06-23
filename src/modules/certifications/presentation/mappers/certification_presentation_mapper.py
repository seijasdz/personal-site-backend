from uuid import UUID

from modules.certifications.application.commands.certification_commands import (
    CertificationTechnologyCommand,
    CreateCertificationCommand,
    DeleteCertificationCommand,
    UpdateCertificationCommand,
)
from modules.certifications.application.dto.certification_results import (
    CertificationListResult,
    CertificationResult,
)
from modules.certifications.presentation.requests.certification_requests import (
    CreateCertificationRequest,
    UpdateCertificationRequest,
)
from modules.certifications.presentation.responses.certification_responses import (
    CertificationListItemResponse,
    CertificationListResponse,
    CertificationResponse,
    CertificationTechnologyResponse,
)


class CertificationPresentationMapper:
    @staticmethod
    def to_create_command(
        request: CreateCertificationRequest,
        *,
        actor_id: UUID,
    ) -> CreateCertificationCommand:
        return CreateCertificationCommand(
            title=request.title,
            issuer=request.issuer,
            issued_at=request.issued_at,
            is_featured=request.is_featured,
            actor_id=actor_id,
            slug=request.slug,
            expires_at=request.expires_at,
            credential_id=request.credential_id,
            credential_url=request.credential_url,
            badge_media_id=request.badge_media_id,
            badge_key=request.badge_key,
            badge_image_url=request.badge_image_url,
            technologies=_to_technology_commands(request.technologies),
        )

    @staticmethod
    def to_update_command(
        certification_id: UUID,
        request: UpdateCertificationRequest,
        *,
        actor_id: UUID,
    ) -> UpdateCertificationCommand:
        return UpdateCertificationCommand(
            certification_id=certification_id,
            title=request.title,
            issuer=request.issuer,
            issued_at=request.issued_at,
            is_featured=request.is_featured,
            actor_id=actor_id,
            slug=request.slug,
            expires_at=request.expires_at,
            credential_id=request.credential_id,
            credential_url=request.credential_url,
            badge_media_id=request.badge_media_id,
            badge_key=request.badge_key,
            badge_image_url=request.badge_image_url,
            technologies=_to_technology_commands(request.technologies),
        )

    @staticmethod
    def to_delete_command(
        certification_id: UUID,
        *,
        actor_id: UUID,
    ) -> DeleteCertificationCommand:
        return DeleteCertificationCommand(
            certification_id=certification_id,
            actor_id=actor_id,
        )

    @staticmethod
    def to_certification_response(result: CertificationResult) -> CertificationResponse:
        return CertificationResponse(
            certification_id=result.certification_id,
            title=result.title,
            slug=result.slug,
            issuer=result.issuer,
            issued_at=result.issued_at,
            expires_at=result.expires_at,
            credential_id=result.credential_id,
            credential_url=result.credential_url,
            is_featured=result.is_featured,
            badge_media_id=result.badge_media_id,
            badge_key=result.badge_key,
            badge_image_url=result.badge_image_url,
            technologies=[
                CertificationTechnologyResponse(
                    technology_id=item.technology_id,
                    display_order=item.display_order,
                )
                for item in result.technologies
            ],
            created_by=result.created_by,
            updated_by=result.updated_by,
            created_at=result.created_at,
            updated_at=result.updated_at,
        )

    @staticmethod
    def to_list_response(result: CertificationListResult) -> CertificationListResponse:
        return CertificationListResponse(
            items=[
                CertificationListItemResponse(
                    certification_id=item.certification_id,
                    title=item.title,
                    slug=item.slug,
                    issuer=item.issuer,
                    issued_at=item.issued_at,
                    expires_at=item.expires_at,
                    is_featured=item.is_featured,
                    badge_key=item.badge_key,
                    badge_image_url=item.badge_image_url,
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


def _to_technology_commands(
    technologies,
) -> list[CertificationTechnologyCommand]:
    return [
        CertificationTechnologyCommand(
            technology_id=item.technology_id,
            display_order=item.display_order,
        )
        for item in technologies
    ]
