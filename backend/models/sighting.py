import uuid
from datetime import datetime, timezone

from geoalchemy2 import Geography
from sqlalchemy import String, Text, Integer, DateTime, ForeignKey, ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.database import Base


class Sighting(Base):
    __tablename__ = "sightings"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String, ForeignKey("users.id"), nullable=False)
    entity_id: Mapped[str | None] = mapped_column(String, ForeignKey("ghost_entities.id"), nullable=True)

    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    photo_urls: Mapped[list[str]] = mapped_column(ARRAY(Text), default=list)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)

    # PostGIS geography point — (longitude, latitude)
    location = mapped_column(Geography(geometry_type="POINT", srid=4326), nullable=False)

    credibility: Mapped[int] = mapped_column(Integer, default=50)
    occurred_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    user: Mapped["User"] = relationship(back_populates="sightings")  # noqa: F821
    entity: Mapped["GhostEntity | None"] = relationship(back_populates="sightings")  # noqa: F821
    reactions: Mapped[list["Reaction"]] = relationship(back_populates="sighting")  # noqa: F821
    comments: Mapped[list["Comment"]] = relationship(back_populates="sighting")  # noqa: F821
