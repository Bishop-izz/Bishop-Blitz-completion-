import re
from typing import Any
from sqlalchemy.ext.declarative import declared_attr
from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models with automatic table naming."""
    id: Any
    __name__: str

    # Generate __tablename__ automatically (e.g. UserProfile -> user_profile)
    @declared_attr
    @classmethod
    def __tablename__(cls) -> str:
        name = cls.__name__
        return re.sub(r'(?<!^)(?=[A-Z])', '_', name).lower()
