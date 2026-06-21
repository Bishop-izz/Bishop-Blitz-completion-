import uuid
from datetime import datetime, timezone
from typing import List
from sqlalchemy import String, Text, DateTime, JSON, Uuid
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base_class import Base

class Book(Base):
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    author: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    
    # Store book concepts (e.g. ["Opposition", "Outpost Square", "Pawn Structure"])
    key_concepts: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    
    difficulty_level: Mapped[str] = mapped_column(String(50), nullable=False) # Beginner, Intermediate, Advanced, Master
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=lambda: datetime.now(timezone.utc), 
        nullable=False
    )
