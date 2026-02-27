from abc import ABC, abstractmethod
from typing import Dict
from sqlalchemy.orm import Session

from auth.identity_provider.claims import Claims
from auth.user.user_service import UserService
from schema.user import User

class IDPWrapper(ABC):
    """Abstract base class for an Identity Provider wrapper"""
    
    @abstractmethod
    def generate_authorize_url(
        self, state: str, code_challenge: str
    ) -> str:
        pass

    @abstractmethod
    async def exchange_code_for_token(
        self, code: str, code_verifier: str
    ) -> Dict[str, str]:
        """
        Exchange authorization code + PKCE verifier for tokens.
        Returns a dict with keys: access_token, id_token, refresh_token (optional)
        """
        pass

    @abstractmethod
    def verify_access_token(self, id_token: str) -> Claims:
        """
        Verify the ID token (signature, issuer, audience, expiry)
        Return claims dict
        """
        pass

    @abstractmethod
    def get_or_create_user(self, claims: Claims, userService: UserService, db: Session) -> User:
        """
        Given ID token claims, retrieve or create a local user in DB
        """
        pass