import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING
from sqlalchemy import String, Integer, DateTime, ForeignKey, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base_class import Base

if TYPE_CHECKING:
    from app.models.game import Game
    from app.models.analysis import Analysis

class Move(Base):
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    game_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("game.id", ondelete="CASCADE"), nullable=False)
    
    move_number: Mapped[int] = mapped_column(Integer, nullable=False) # e.g. 1 (for white's first move AND black's first move, or incremented by half-moves. Standard chess PGN increments move count on White's turn).
    player_color: Mapped[str] = mapped_column(String(10), nullable=False) # white, black
    
    from_square: Mapped[str] = mapped_column(String(2), nullable=False) # e.g. "e2"
    to_square: Mapped[str] = mapped_column(String(2), nullable=False) # e.g. "e4"
    san: Mapped[str] = mapped_column(String(15), nullable=False) # e.g. "e4", "Nf3", "O-O"
    
    fen_after: Mapped[str] = mapped_column(String(255), nullable=False)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=lambda: datetime.now(timezone.utc), 
        nullable=False
    )
    
    # Relationships
    game: Mapped["Game"] = relationship("Game", back_populates="moves")
    analysis: Mapped["Analysis"] = relationship("Analysis", back_populates="move", uselist=False, cascade="all, delete-orphan")
