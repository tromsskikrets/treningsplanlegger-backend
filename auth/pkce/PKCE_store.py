from datetime import datetime
from typing import Optional
from abc import ABC, abstractmethod

from pydantic import BaseModel

class PKCEState(BaseModel):
    code_verifier: str
    expires_at: datetime
    redirect_to: Optional[str] = None


class PKCEStore(ABC):
    """Abstract base class for a PKCE store"""

    @abstractmethod
    def generate_state(self) -> str:
        """Generate a cryptographically secure random state string"""
        pass

    @abstractmethod
    def generate_verifier(self) -> str:
        """Generate a PKCE code verifier"""
        pass

    @abstractmethod
    def generate_challenge(self, code_verifier: str) -> str:
        """Generate the PKCE code challenge (S256)"""
        pass

    @abstractmethod
    def store(self, state: str, code_verifier: str, redirect_to: Optional[str] = None):
        """Store the code verifier for a given state"""
        pass

    @abstractmethod
    def pop(self, state: str) -> Optional[PKCEState]:
        """Retrieve and remove the code verifier for a state"""
        pass