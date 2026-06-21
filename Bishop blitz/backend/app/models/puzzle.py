import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING, List
from sqlalchemy import String, Integer, Boolean, DateTime, ForeignKey, JSON, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base_class import Base

if TYPE_CHECKING:
    from app.models.user import User

class Puzzle(Base):
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    fen: Mapped[str] = mapped_column(String(255), nullable=False)
    solution: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False) # e.g. ["e4e5", "f4f5"]
    rating: Mapped[int] = mapped_column(Integer, index=True, nullable=False)
    category: Mapped[str] = mapped_column(String(100), index=True, nullable=False) # e.g. Fork, Pin, Mate in 2
    description: Mapped[str] = mapped_column(Text, nullable=False)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=lambda: datetime.now(timezone.utc), 
        nullable=False
    )
    
    # Relationships
    attempts: Mapped[List["PuzzleAttempt"]] = relationship("PuzzleAttempt", back_populates="puzzle", cascade="all, delete-orphan")


class PuzzleAttempt(Base):
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    puzzle_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("puzzle.id", ondelete="CASCADE"), nullable=False)
    
    is_successful: Mapped[bool] = mapped_column(Boolean, nullable=False)
    time_taken: Mapped[int] = mapped_column(Integer, nullable=False) # in seconds
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=lambda: datetime.now(timezone.utc), 
        nullable=False
    )
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="puzzle_attempts")
    puzzle: Mapped["Puzzle"] = relationship("Puzzle", back_populates="attempts")
