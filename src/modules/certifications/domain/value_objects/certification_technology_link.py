from dataclasses import dataclass
from uuid import UUID

from modules.certifications.domain.exceptions.certification_errors import (
    InvalidCertificationError,
)


@dataclass(frozen=True)
class CertificationTechnologyLink:
    technology_id: UUID
    display_order: int

    def __post_init__(self) -> None:
        if self.display_order < 0:
            raise InvalidCertificationError(
                "Technology display_order must be greater than or equal to 0."
            )
