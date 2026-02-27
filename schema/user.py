
from pydantic import BaseModel

from auth.user.user_roles import UserRole

class User(BaseModel):
    id: int
    sub: str
    user_name: str
    email: str
    role: UserRole

    class Config:
        from_attributes = True
