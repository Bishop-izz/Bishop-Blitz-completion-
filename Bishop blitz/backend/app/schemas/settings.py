import uuid
from typing import Optional
from pydantic import BaseModel

class SettingsBase(BaseModel):
    theme: str = "dark"
    board_theme: str = "classic-wood"
    piece_theme: str = "neo"
    sound_effects: bool = True
    analysis_depth: int = 16

class SettingsUpdate(BaseModel):
    theme: Optional[str] = None
    board_theme: Optional[str] = None
    piece_theme: Optional[str] = None
    sound_effects: Optional[bool] = None
    analysis_depth: Optional[int] = None

class SettingsResponse(SettingsBase):
    id: uuid.UUID
    user_id: uuid.UUID

    class Config:
        from_attributes = True
        json_encoders = {
            uuid.UUID: lambda u: str(u)
        }
