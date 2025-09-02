from typing import Optional
from pydantic import BaseModel

class TelegramUserSchema(BaseModel):
    id: int
    first_name: str
    last_name: Optional[str] = None
    username: Optional[str] = None
    language_code: Optional[str] = None
    name: Optional[str] = None
    photo_url: Optional[str] = None
    is_premium: Optional[bool] = False
