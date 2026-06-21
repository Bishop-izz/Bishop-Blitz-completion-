import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING
from sqlalchemy import String, Boolean, DateTime, ForeignKey, Integer, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base_class import Base

if TYPE_CHECKING:
    from app.models.user import User

class Settings(Base):
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("user.id", ondelete="CASCADE"), unique=True, nullable=False)
    
    # Customizations
    theme: Mapped[str] = mapped_column(String(50), default="dark", nullable=False) # dark, light
    board_theme: Mapped[str] = mapped_column(String(50), default="classic-wood", nullable=False) # classic-wood, green-forest, ocean-breeze, glassmorphic
    piece_theme: Mapped[str] = mapped_column(String(50), default="neo", nullable=False) # neo, classic, wood, alpha
    sound_effects: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    analysis_depth: Mapped[int] = mapped_column(Integer, default=16, nullable=False)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=lambda: datetime.now(timezone.utc), 
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="settings")
