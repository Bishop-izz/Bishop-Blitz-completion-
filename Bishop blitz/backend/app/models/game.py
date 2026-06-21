import uuid
from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy import String, DateTime, Uuid, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base_class import Base

class Game(Base):
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    white_player_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, nullable=True)
    black_player_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid, nullable=True)
    
    white_player_name: Mapped[str] = mapped_column(String(255), default="White")
    black_player_name: Mapped[str] = mapped_column(String(255), default="Black")
    
    white_player_type: Mapped[str] = mapped_column(String(50), default="human") # human, bot
    black_player_type: Mapped[str] = mapped_column(String(50), default="human") # human, bot
    
    # Starting FEN is default
    fen: Mapped[str] = mapped_column(String(255), default="rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1")
    pgn: Mapped[str] = mapped_column(Text, default="")
    
    status: Mapped[str] = mapped_column(String(50), default="active") # active, completed, aborted
    winner_color: Mapped[Optional[str]] = mapped_column(String(10), nullable=True) # white, black, draw
    draw_reason: Mapped[Optional[str]] = mapped_column(String(100), nullable=True) # stalemate, threefold, insufficient, 50-move, agreement
    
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
    moves: Mapped[List["Move"]] = relationship("Move", back_populates="game", cascade="all, delete-orphan")
