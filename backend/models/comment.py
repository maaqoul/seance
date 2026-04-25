import uuid
import enum
from datetime import datetime, timezone

from sqlalchemy import String, Text, DateTime, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.database import Base


class CommentFlair(str, enum.Enum):
    believer = "believer"
    skeptic = "skeptic"


class Comment(Base):
    __tablename__ = "comments"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String, ForeignKey("users.id"), nullable=False)
    sighting_id: Mapped[str] = mapped_column(String, ForeignKey("sightings.id"), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    flair: Mapped[CommentFlair | None] = mapped_column(SAEnum(CommentFlair), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    user: Mapped["User"] = relationship()  # noqa: F821
    sighting: Mapped["Sighting"] = relationship(back_populates="comments")  # noqa: F821
