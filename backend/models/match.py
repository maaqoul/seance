import uuid
from datetime import datetime, timezone

from sqlalchemy import String, DateTime, ForeignKey, Text, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from core.database import Base


class ReactionType(str, enum.Enum):
    felt_this = "felt_this"
    skeptic = "skeptic"
    spooked = "spooked"


class Reaction(Base):
    __tablename__ = "reactions"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String, ForeignKey("users.id"), nullable=False)
    sighting_id: Mapped[str] = mapped_column(String, ForeignKey("sightings.id"), nullable=False)
    type: Mapped[ReactionType] = mapped_column(SAEnum(ReactionType), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    user: Mapped["User"] = relationship(back_populates="reactions")  # noqa: F821
    sighting: Mapped["Sighting"] = relationship(back_populates="reactions")  # noqa: F821


class Match(Base):
    __tablename__ = "matches"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_a_id: Mapped[str] = mapped_column(String, ForeignKey("users.id"), nullable=False)
    user_b_id: Mapped[str] = mapped_column(String, ForeignKey("users.id"), nullable=False)
    sighting_id: Mapped[str] = mapped_column(String, ForeignKey("sightings.id"), nullable=False)
    entity_id: Mapped[str | None] = mapped_column(String, ForeignKey("ghost_entities.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    match_id: Mapped[str] = mapped_column(String, ForeignKey("matches.id"), nullable=False)
    sender_id: Mapped[str] = mapped_column(String, ForeignKey("users.id"), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
