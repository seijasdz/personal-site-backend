from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, Integer, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from infra.database.base import Base


class ExperienceEntryTechnologyModel(Base):
    __tablename__ = "experience_entry_technologies"
    __table_args__ = (
        CheckConstraint(
            "display_order >= 0",
            name="ck_experience_entry_technologies_display_order",
        ),
    )

    experience_entry_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("experience_entries.id", ondelete="CASCADE"),
        primary_key=True,
    )
    technology_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("technologies.id"),
        primary_key=True,
    )
    display_order: Mapped[int] = mapped_column(Integer, nullable=False)
