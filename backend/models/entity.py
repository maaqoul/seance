import uuid
from datetime import datetime, timezone

from geoalchemy2 import Geography
from sqlalchemy import String, Text, Integer, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.database import Base


class GhostEntity(Base):
    __tablename__ = "ghost_entities"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    cover_photo_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    sighting_count: Mapped[int] = mapped_column(Integer, default=1)

    # Centroid of all linked sightings — updated as new sightings are added
    location = mapped_column(Geography(geometry_type="POINT", srid=4326), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    sightings: Mapped[list["Sighting"]] = relationship(back_populates="entity")  # noqa: F821
