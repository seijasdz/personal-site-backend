from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from core.security.clock import Clock, SystemClock
from modules.certifications.application.commands.certification_commands import (
    UpdateCertificationCommand,
)
from modules.certifications.application.dto.certification_results import (
    CertificationResult,
)
from modules.certifications.application.exceptions.certification_application_errors import (  # noqa: E501
    CertificationNotFoundError,
    InvalidCertificationOperationError,
)
from modules.certifications.application.mappers.certification_application_mapper import (  # noqa: E501
    CertificationApplicationMapper,
)
from modules.certifications.application.slug_resolution import (
    resolve_certification_slug,
)
from modules.certifications.application.use_cases.reference_validation import (
    validate_certification_references,
)
from modules.certifications.domain.exceptions.certification_errors import (
    InvalidCertificationError,
)
from modules.certifications.domain.repositories.certification_repository import (
    CertificationRepository,
)
from modules.media.application.contracts.media_asset_existence_port import (
    MediaAssetExistencePort,
)
from modules.technologies.application.contracts.technology_existence_port import (
    TechnologyExistencePort,
)
from shared.domain.contracts.slug_service import SlugService
from shared.domain.services.default_slug_service import DefaultSlugService

RepositoryFactory = Callable[[object], CertificationRepository]


class UpdateCertificationUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
        media_asset_existence_port: MediaAssetExistencePort,
        technology_existence_port: TechnologyExistencePort,
        slug_service: SlugService | None = None,
        clock: Clock | None = None,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory
        self._media_asset_existence_port = media_asset_existence_port
        self._technology_existence_port = technology_existence_port
        self._slug_service = slug_service or DefaultSlugService()
        self._clock = clock or SystemClock()

    async def execute(self, command: UpdateCertificationCommand) -> CertificationResult:
        slug = resolve_certification_slug(
            title=command.title,
            slug=command.slug,
            slug_service=self._slug_service,
        )
        await validate_certification_references(
            badge_media_id=command.badge_media_id,
            technologies=command.technologies,
            media_asset_existence_port=self._media_asset_existence_port,
            technology_existence_port=self._technology_existence_port,
        )

        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            certification = await repository.get_by_id(command.certification_id)
            if certification is None:
                raise CertificationNotFoundError(
                    f"Certification not found: {command.certification_id!r}."
                )

            now = self._clock.now()
            try:
                certification.update(
                    title=command.title,
                    slug=slug.value,
                    issuer=command.issuer,
                    issued_at=command.issued_at,
                    expires_at=command.expires_at,
                    credential_id=command.credential_id,
                    credential_url=command.credential_url,
                    is_featured=command.is_featured,
                    badge_media_id=command.badge_media_id,
                    badge_key=command.badge_key,
                    badge_image_url=command.badge_image_url,
                    technologies=CertificationApplicationMapper.to_technology_links(
                        command.technologies
                    ),
                    updated_by=command.actor_id,
                    updated_at=now,
                )
            except InvalidCertificationError as error:
                raise InvalidCertificationOperationError(str(error)) from error

            await repository.save(certification)
            await unit_of_work.commit()

        return CertificationApplicationMapper.to_certification_result(certification)
