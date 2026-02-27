from datetime import datetime
from pydantic import BaseModel


class UserSession(BaseModel):
    user_id: int
    sub: str  # IDP subject
    created_at: datetime
    expires_at: datetime
