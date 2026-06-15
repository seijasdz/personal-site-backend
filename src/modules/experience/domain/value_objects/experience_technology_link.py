from dataclasses import dataclass
from uuid import UUID

from modules.experience.domain.exceptions.experience_errors import (
    InvalidExperienceError,
)


@dataclass(frozen=True)
class ExperienceTechnologyLink:
    technology_id: UUID
    display_order: int

    def __post_init__(self) -> None:
        if self.display_order < 0:
            raise InvalidExperienceError(
                "Technology display_order must be greater than or equal to 0."
            )
