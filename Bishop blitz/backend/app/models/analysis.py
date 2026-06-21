import uuid
from typing import TYPE_CHECKING, List, Dict, Any, Optional
from sqlalchemy import String, Float, ForeignKey, JSON, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base_class import Base

if TYPE_CHECKING:
    from app.models.move import Move

class Analysis(Base):
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    move_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("move.id", ondelete="CASCADE"), unique=True, nullable=False)
    
    evaluation_before: Mapped[float] = mapped_column(Float, nullable=False) # e.g. +0.50 (relative to White)
    evaluation_after: Mapped[float] = mapped_column(Float, nullable=False)
    evaluation_difference: Mapped[float] = mapped_column(Float, nullable=False)
    
    suggested_best_move: Mapped[str] = mapped_column(String(10), nullable=False) # e.g. "e2e4" (UCI format)
    alternative_lines: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False) # list of lines with evaluation/moves
    
    # Classification: Brilliant, Great, Best, Excellent, Good, Inaccuracy, Mistake, Blunder, Missed Win, Forced Move
    classification: Mapped[str] = mapped_column(String(50), nullable=False)
    commentary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Relationships
    move: Mapped["Move"] = relationship("Move", back_populates="analysis")
