from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, Integer, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from infra.database.base import Base


class CertificationTechnologyModel(Base):
    __tablename__ = "certification_technologies"
    __table_args__ = (
        CheckConstraint(
            "display_order >= 0",
            name="ck_certification_technologies_display_order",
        ),
    )

    certification_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("certifications.id", ondelete="CASCADE"),
        primary_key=True,
    )
    technology_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("technologies.id"),
        primary_key=True,
    )
    display_order: Mapped[int] = mapped_column(Integer, nullable=False)
