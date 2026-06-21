import uuid
from typing import Dict, Any, Optional
from sqlalchemy import String, Text, JSON, Uuid
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base_class import Base

class Opening(Base):
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    eco_code: Mapped[str] = mapped_column(String(10), index=True, nullable=False) # e.g. "B50"
    name: Mapped[str] = mapped_column(String(255), index=True, nullable=False) # e.g. "Sicilian Defense"
    variation: Mapped[Optional[str]] = mapped_column(String(255), nullable=True) # e.g. "Najdorf Variation"
    main_line: Mapped[str] = mapped_column(Text, nullable=False) # e.g. "1. e4 c5 2. Nf3 d6"
    
    # Store statistic objects (e.g. { "white_win": 38.2, "black_win": 32.5, "draw": 29.3 })
    statistics: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    
    # Store list of plan strings (e.g. ["Control d5 square", "Initiate queenside pawn storm"])
    common_plans: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
