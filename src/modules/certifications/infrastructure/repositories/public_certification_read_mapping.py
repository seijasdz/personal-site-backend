from modules.certifications.domain.read_models.public_certification_read_models import (
    PublicCertificationListItemReadModel,
    PublicCertificationTechnologyReadModel,
)
from modules.certifications.infrastructure.database.certification_model import (
    CertificationModel,
)
from modules.certifications.infrastructure.database.certification_technology_model import (  # noqa: E501
    CertificationTechnologyModel,
)


def map_list_item_model(
    model: CertificationModel,
    *,
    technology_models: list[CertificationTechnologyModel],
) -> PublicCertificationListItemReadModel:
    technologies = sorted(technology_models, key=lambda item: item.display_order)
    return PublicCertificationListItemReadModel(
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
            PublicCertificationTechnologyReadModel(
                technology_id=link.technology_id,
                display_order=link.display_order,
            )
            for link in technologies
        ],
        created_at=model.created_at,
        updated_at=model.updated_at,
    )
