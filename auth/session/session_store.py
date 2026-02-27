from abc import ABC, abstractmethod
from typing import Optional, Tuple

from auth.session.session_model import UserSession


class SessionStore(ABC):
    """Abstract base class for session storage"""

    @abstractmethod
    def create(self, user_id: int, sub: str) -> Tuple[str, UserSession]:
        pass

    @abstractmethod
    def get(self, session_id: str) -> Optional[UserSession]:
        pass

    @abstractmethod
    def delete(self, session_id: str) -> None:
        pass
