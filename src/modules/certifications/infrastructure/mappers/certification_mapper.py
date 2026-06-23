from modules.certifications.domain.entities.certification import Certification
from modules.certifications.domain.value_objects.certification_technology_link import (
    CertificationTechnologyLink,
)
from modules.certifications.infrastructure.database.certification_model import (
    CertificationModel,
)
from modules.certifications.infrastructure.database.certification_technology_model import (  # noqa: E501
    CertificationTechnologyModel,
)


class CertificationMapper:
    @staticmethod
    def to_domain(
        model: CertificationModel,
        *,
        technology_models: list[CertificationTechnologyModel],
    ) -> Certification:
        technologies = sorted(technology_models, key=lambda item: item.display_order)
        return Certification(
            id=model.id,
            title=model.title,
            slug=model.slug,
            issuer=model.issuer,
            issued_at=model.issued_at,
            expires_at=model.expires_at,
            credential_id=model.credential_id,
            credential_url=model.credential_url,
            is_featured=model.is_featured,
            badge_media_id=model.badge_media_id,
            badge_key=model.badge_key,
            badge_image_url=model.badge_image_url,
            technologies=[
                CertificationTechnologyLink(
                    technology_id=link.technology_id,
                    display_order=link.display_order,
                )
                for link in technologies
            ],
            created_by=model.created_by,
            updated_by=model.updated_by,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    @staticmethod
    def to_model(entity: Certification) -> CertificationModel:
        return CertificationModel(
            id=entity.id,
            title=entity.title,
            slug=entity.slug,
            issuer=entity.issuer,
            issued_at=entity.issued_at,
            expires_at=entity.expires_at,
            credential_id=entity.credential_id,
            credential_url=entity.credential_url,
            is_featured=entity.is_featured,
            badge_media_id=entity.badge_media_id,
            badge_key=entity.badge_key,
            badge_image_url=entity.badge_image_url,
            created_by=entity.created_by,
            updated_by=entity.updated_by,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )

    @staticmethod
    def update_model(model: CertificationModel, entity: Certification) -> None:
        model.title = entity.title
        model.slug = entity.slug
        model.issuer = entity.issuer
        model.issued_at = entity.issued_at
        model.expires_at = entity.expires_at
        model.credential_id = entity.credential_id
        model.credential_url = entity.credential_url
        model.is_featured = entity.is_featured
        model.badge_media_id = entity.badge_media_id
        model.badge_key = entity.badge_key
        model.badge_image_url = entity.badge_image_url
        model.updated_by = entity.updated_by
        model.updated_at = entity.updated_at

    @staticmethod
    def to_technology_models(
        entity: Certification,
    ) -> list[CertificationTechnologyModel]:
        return [
            CertificationTechnologyModel(
                certification_id=entity.id,
                technology_id=link.technology_id,
                display_order=link.display_order,
            )
            for link in entity.technologies
        ]
