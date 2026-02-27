from pydantic import BaseModel, ConfigDict
from typing import Dict
from datetime import date, datetime

class Claims(BaseModel):
    # OIDC params
    exp: int
    iat: int
    auth_time: int
    jti: str
    iss: str
    sub: str
    typ: str
    azp: str
    sid: str
    acr: str
    scope: str

    # Buypass internal sub
    bp_id_sub: str

    # Min idrett paramaters
    email_verified: bool
    address: Dict[str, str]
    birthdate: str
    gender: str
    name: str
    preferred_username: str
    given_name: str
    family_name: str
    email: str

    model_config = ConfigDict(
        frozen=True,             # make claims immutable
        populate_by_name=True,
    )

    @property
    def expires_at(self) -> datetime:
        return datetime.fromtimestamp(self.exp)

    @property
    def issued_at(self) -> datetime:
        return datetime.fromtimestamp(self.iat)
    
    @property
    def birthday(self) -> date:
        return date.fromisoformat(self.birthdate)
