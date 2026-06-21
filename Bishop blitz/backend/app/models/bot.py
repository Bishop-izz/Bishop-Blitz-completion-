import uuid
from typing import List
from sqlalchemy import String, Integer, Boolean, JSON, Uuid
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base_class import Base

class Bot(Base):
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    avatar: Mapped[str] = mapped_column(String(255), nullable=False)
    personality: Mapped[str] = mapped_column(String(1000), nullable=False)
    preferred_openings: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False) # e.g. ["Sicilian Defense", "Ruy Lopez"]
    playing_style: Mapped[str] = mapped_column(String(255), nullable=False) # e.g. "aggressive", "positional", "tactical"
    difficulty_level: Mapped[str] = mapped_column(String(50), nullable=False) # e.g. "Beginner", "Intermediate", "Advanced", "Master", "Insane"
    rating: Mapped[int] = mapped_column(Integer, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
